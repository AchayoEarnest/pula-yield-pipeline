import duckdb

from src import areas


def build():
    con = duckdb.connect()
    con.execute("CREATE TABLE dim_district AS SELECT 'd1' district_id, 'S' state_name, 'A' district_name "
                "UNION ALL SELECT 'd2', 'S', 'B'")
    con.execute("CREATE TABLE dim_crop AS SELECT 'Rice' crop, false is_aggregate "
                "UNION ALL SELECT 'Total Foodgrain', true")
    con.execute("CREATE TABLE district_match AS SELECT 'd1' district_id, 1000.0 land_area_ha "
                "UNION ALL SELECT 'd2', NULL")
    con.execute("""CREATE TABLE fact_crop_yield AS
        SELECT 'd1' district_id, 2000 crop_year, 'Kharif' season, 'Rice' crop, 1500.0 area_ha
        UNION ALL SELECT 'd1', 2000, 'Kharif', 'Total Foodgrain', 9999.0
        UNION ALL SELECT 'd1', 2001, 'Kharif', 'Rice', 400.0
        UNION ALL SELECT 'd2', 2000, 'Kharif', 'Rice', 50.0""")
    return con


def test_ratio_uses_real_crops_only_and_flags_impossible_values():
    con = build()
    result = areas.run_area_check(con)
    rows = dict(con.execute("SELECT crop_year, ratio FROM area_check").fetchall())
    assert rows == {2000: 1.5, 2001: 0.4}      # the aggregate row (9999) is not counted
    assert result == {"checked": 2, "over_land_area": 1}


def test_unmatched_districts_are_skipped_not_dropped_from_fact():
    con = build()
    areas.run_area_check(con)
    assert con.execute("SELECT count(*) FROM area_check WHERE state_name = 'S' AND district_name = 'B'"
                       ).fetchall()[0][0] == 0
    assert con.execute("SELECT count(*) FROM fact_crop_yield").fetchall()[0][0] == 4
