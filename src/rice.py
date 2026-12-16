"""Rice yield layer: mean annual rice yield per district for 2010-2014, as a GeoPackage and a map."""
import logging

import duckdb
import geopandas as gpd
import matplotlib

from src import config, geo

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

log = logging.getLogger(__name__)
FIRST_YEAR, LAST_YEAR = 2010, 2014
LAYER = "rice_yield_2010_2014"
OUTPUTS_DIR = config.ROOT / "outputs"

# Annual yield = total production / total area over the seasons of that year (a mean of
# ratios would weight a tiny season as much as the main one). Only pricing-ready rows are used.
# A "Whole Year" row is ignored when the same district-year also has seasonal rows,
# otherwise the same crop would be counted twice.
RICE_SQL = f"""
    WITH r AS (
        SELECT m.shapeID, p.crop_year, p.season, p.production, p.area_ha,
               bool_or(p.season <> 'Whole Year')
                   OVER (PARTITION BY p.district_id, p.crop_year) AS has_seasons
        FROM pricing_yield p JOIN district_match m USING (district_id)
        WHERE p.crop = 'Rice' AND p.crop_year BETWEEN {FIRST_YEAR} AND {LAST_YEAR}
          AND m.shapeID IS NOT NULL
    ), annual AS (
        SELECT shapeID, crop_year, sum(production) / sum(area_ha) AS annual_yield
        FROM r WHERE NOT (has_seasons AND season = 'Whole Year')
        GROUP BY ALL
    )
    SELECT shapeID, avg(annual_yield) AS rice_yield_t_ha, count(*) AS n_years
    FROM annual GROUP BY shapeID ORDER BY shapeID
"""


def rice_table(con: duckdb.DuckDBPyConnection):
    return con.execute(RICE_SQL).df()


def build_layer(rice, polys: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """All district polygons, with the rice yield where there is one (NULL otherwise)."""
    return polys.merge(rice, on="shapeID", how="left").to_crs("EPSG:4326")


def draw_map(layer: gpd.GeoDataFrame, path) -> None:
    fig, ax = plt.subplots(figsize=(9, 10))
    layer.plot(column="rice_yield_t_ha", cmap="viridis", ax=ax, legend=True, linewidth=0.2,
               edgecolor="white", legend_kwds={"label": "tonnes per hectare", "shrink": 0.6},
               missing_kwds={"color": "lightgrey"})
    ax.set_title(f"Average rice yield by district, {FIRST_YEAR}-{LAST_YEAR}\n"
                 "(grey: no usable or matched data)")
    ax.set_axis_off()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    config.setup_logging()
    polys = geo.load_polygons()
    with duckdb.connect(str(config.DB_PATH)) as con:
        rice = rice_table(con)
    layer = build_layer(rice, polys)
    OUTPUTS_DIR.mkdir(exist_ok=True)
    target = OUTPUTS_DIR / "district_rice_yield.gpkg"
    target.unlink(missing_ok=True)
    layer.to_file(target, layer=LAYER, driver="GPKG")
    draw_map(layer, config.REPORTS_DIR / "rice_yield_map.png")
    log.info("Rice yield for %d of %d polygons; wrote %s and the map", len(rice), len(layer), target.name)


if __name__ == "__main__":
    main()
