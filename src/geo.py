"""Match crop districts to boundary polygons."""
import logging
import re
import unicodedata

from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
from rapidfuzz import fuzz

from src import config

log = logging.getLogger(__name__)
EQUAL_AREA = "EPSG:6933"
FUZZY_MIN, FUZZY_MARGIN = 88, 5   # judgement calls: minimum score, and lead over the runner-up
ALIASES = Path(__file__).with_name("district_aliases.csv")
# Districts that were split into several polygons: matching one part would be wrong.
SPLIT = {("assam", "karbianglong"), ("telangana", "warangal")}
# States reorganised after the crop records were compiled: also search the successor or parent.
ALSO_SEARCH = {"jammuandkashmir": ["ladakh"], "andhrapradesh": ["telangana"],
               "telangana": ["andhrapradesh"], "puducherry": ["andhrapradesh"],
               "dadraandnagarhaveli": ["dadraandnagarhavelianddamananddiu"],
               "damananddiu": ["dadraandnagarhavelianddamananddiu"]}


def norm(name: str) -> str:
    """Comparison key: no accents, case, punctuation or spaces; '&' equals 'and'."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", ascii_name.lower().replace("&", "and"))


def load_polygons() -> gpd.GeoDataFrame:
    """District polygons with the state each one lies in (the district file has no state column)."""
    adm1 = gpd.read_file(config.RAW_DIR / "geoBoundaries-IND-ADM1.geojson").to_crs(EQUAL_AREA)
    adm2 = gpd.read_file(config.RAW_DIR / "geoBoundaries-IND-ADM2.geojson").to_crs(EQUAL_AREA)
    adm2["geometry"] = adm2.geometry.make_valid()
    points = gpd.GeoDataFrame(geometry=adm2.representative_point(), crs=EQUAL_AREA)
    joined = gpd.sjoin_nearest(points, adm1[["shapeName", "geometry"]], how="left")
    adm2["state"] = joined[~joined.index.duplicated()]["shapeName"]
    adm2["land_area_ha"] = adm2.geometry.area / 10_000   # square metres to hectares, equal-area projection
    return adm2[["shapeID", "shapeName", "state", "land_area_ha", "geometry"]]


def match_one(state: str, district: str, polys: pd.DataFrame, aliases: dict | None = None) -> dict:
    """Exact name, then a reviewed alias, then a strict fuzzy match, all within the same state."""
    s, d = norm(state), norm(district)
    pool = polys[polys.skey.isin([s, *ALSO_SEARCH.get(s, [])])]
    if (s, d) in SPLIT:
        return {"reason": "district was split into several polygons; matching one part would be wrong"}
    target = (aliases or {}).get((s, d), d)
    hit = pool[pool.dkey == target]
    if len(hit) == 1:
        return {"shapeID": hit.shapeID.iat[0], "method": "alias" if target != d else "exact"}
    if len(hit) > 1:
        return {"reason": "several polygons share this name"}
    scored = sorted(((fuzz.ratio(d, k), k, i) for k, i in zip(pool.dkey, pool.shapeID)), reverse=True)
    best = scored[0] if scored else (0, "", None)
    runner_up = scored[1][0] if len(scored) > 1 else 0
    if best[0] >= FUZZY_MIN and best[0] - runner_up >= FUZZY_MARGIN:
        return {"shapeID": best[2], "method": "fuzzy"}
    elsewhere = polys[polys.dkey == d]
    if len(elsewhere):
        return {"reason": f"name exists only in another state ({', '.join(elsewhere.state)})"}
    if best[0] >= 65:
        closest = pool.loc[pool.shapeID == best[2], "shapeName"].iat[0]
        return {"reason": f"spelling differs too much to accept automatically (closest: {closest}, {best[0]:.0f})"}
    return {"reason": "no similar polygon: renamed, split, merged or a data-entry error"}


def resolution(reason: str) -> str:
    """How to resolve each type of matching failure."""
    if "was split" in reason:
        return "use boundaries from the data's era, or merge the successor polygons and match to the merged area"
    if "another state" in reason:
        return "check for a state reorganisation, then add the successor state to ALSO_SEARCH"
    if "spelling differs" in reason:
        return "verify against the Local Government Directory, then add it to district_aliases.csv"
    if "several polygons" in reason:
        return "choose by location or by official district code"
    return "look up renames or mergers, then add an alias; if the district no longer exists, use era boundaries"


def match_districts(districts: pd.DataFrame, polys: gpd.GeoDataFrame) -> pd.DataFrame:
    table = polys.drop(columns="geometry").assign(skey=polys.state.map(norm), dkey=polys.shapeName.map(norm))
    alias_rows = pd.read_csv(ALIASES, comment="#") if ALIASES.exists() else pd.DataFrame(
        columns=["state_name", "district_name", "polygon_name"])
    aliases = {(norm(a.state_name), norm(a.district_name)): norm(a.polygon_name)
               for a in alias_rows.itertuples()}
    rows = [match_one(r.state_name, r.district_name, table, aliases) for r in districts.itertuples()]
    out = pd.concat([districts.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    for col in ("shapeID", "method", "reason"):
        if col not in out:
            out[col] = None
    return out


def main() -> None:
    config.setup_logging()
    polys = load_polygons()
    with duckdb.connect(str(config.DB_PATH)) as con:
        districts = con.execute("SELECT * FROM dim_district ORDER BY state_name, district_name").df()
        matched = match_districts(districts, polys).merge(
            polys[["shapeID", "land_area_ha"]], on="shapeID", how="left")
        con.execute("CREATE OR REPLACE TABLE district_match AS SELECT * FROM matched")
    config.REPORTS_DIR.mkdir(exist_ok=True)
    unmatched = matched[matched.shapeID.isna()]
    unmatched = unmatched.assign(resolve=unmatched.reason.map(resolution))
    unmatched[["state_name", "district_name", "reason", "resolve"]].to_csv(
        config.REPORTS_DIR / "unmatched_districts.csv", index=False)
    matched[matched.method.isin(["alias", "fuzzy"])].merge(polys[["shapeID", "shapeName"]], on="shapeID")[
        ["method", "state_name", "district_name", "shapeName"]].to_csv(
        config.REPORTS_DIR / "non_exact_matches.csv", index=False)
    counts = matched.method.value_counts().to_dict()
    log.info("Matched %d of %d districts (%s); %d unmatched",
             len(matched) - len(unmatched), len(matched), counts, len(unmatched))


if __name__ == "__main__":
    main()
