"""Compare each district's cropped area with its land area, and flag impossible values."""
import logging

import duckdb

from src import config

log = logging.getLogger(__name__)

# Total area of real crops (aggregates excluded) per district and season, against land area.
AREA_CHECK_SQL = """
    CREATE OR REPLACE TABLE area_check AS
    SELECT d.state_name, d.district_name, f.crop_year, f.season,
           sum(f.area_ha) AS crop_area_ha,
           round(any_value(m.land_area_ha)) AS land_area_ha,
           round(sum(f.area_ha) / any_value(m.land_area_ha), 3) AS ratio
    FROM fact_crop_yield f
    JOIN dim_district d USING (district_id)
    JOIN dim_crop c USING (crop)
    JOIN district_match m USING (district_id)
    WHERE NOT c.is_aggregate AND m.land_area_ha IS NOT NULL
    GROUP BY ALL
"""


def run_area_check(con: duckdb.DuckDBPyConnection) -> dict:
    """Build the area_check table and the report. Nothing is deleted: this only flags."""
    con.execute(AREA_CHECK_SQL)
    total, over = con.execute("SELECT count(*), count(*) FILTER (WHERE ratio > 1) FROM area_check").fetchall()[0]
    config.REPORTS_DIR.mkdir(exist_ok=True)
    con.execute(f"""COPY (SELECT * FROM area_check WHERE ratio > 1
                          ORDER BY ratio DESC, state_name, district_name, crop_year, season LIMIT 100)
                    TO '{config.REPORTS_DIR / "area_check.csv"}' (HEADER)""")
    return {"checked": total, "over_land_area": over}


def main() -> None:
    config.setup_logging()
    with duckdb.connect(str(config.DB_PATH)) as con:
        result = run_area_check(con)
    log.info("District-seasons checked: %(checked)s; crop area above land area: %(over_land_area)s", result)


if __name__ == "__main__":
    main()
