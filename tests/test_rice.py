import duckdb
import geopandas as gpd
from shapely.geometry import box

from src import rice


def build():
    con = duckdb.connect()
    con.execute("CREATE TABLE district_match AS SELECT 'd1' district_id, 'p1' shapeID "
                "UNION ALL SELECT 'd2', 'p2' UNION ALL SELECT 'd3', NULL")
    rows = [
        # d1, 2010: two seasons (the Whole Year row must be ignored), 300/100 and 100/100 -> 400/200 = 2.0
        ("d1", 2010, "Kharif", "Rice", 100.0, 300.0), ("d1", 2010, "Rabi", "Rice", 100.0, 100.0),
        ("d1", 2010, "Whole Year", "Rice", 999.0, 999.0),
        # d1, 2011: only a Whole Year row, which is kept -> 4.0
        ("d1", 2011, "Whole Year", "Rice", 100.0, 400.0),
        # outside the period, another crop, and a district without a polygon: all ignored
        ("d1", 2009, "Kharif", "Rice", 100.0, 900.0), ("d1", 2010, "Kharif", "Wheat", 100.0, 900.0),
        ("d3", 2010, "Kharif", "Rice", 100.0, 900.0),
        ("d2", 2012, "Kharif", "Rice", 50.0, 100.0),
    ]
    values = ", ".join(f"('{a}', {b}, '{c}', '{d}', {e}, {f})" for a, b, c, d, e, f in rows)
    con.execute(f"CREATE TABLE pricing_yield AS SELECT * FROM (VALUES {values}) "
                "t(district_id, crop_year, season, crop, area_ha, production)")
    return con


def test_annual_yield_is_total_production_over_total_area_without_double_counting():
    out = rice.rice_table(build()).set_index("shapeID")
    assert out.loc["p1", "rice_yield_t_ha"] == 3.0      # mean of 2.0 (2010) and 4.0 (2011)
    assert out.loc["p1", "n_years"] == 2
    assert out.loc["p2", "rice_yield_t_ha"] == 2.0
    assert set(out.index) == {"p1", "p2"}                # unmatched district and other crops excluded


def test_layer_keeps_every_polygon_and_leaves_missing_yield_empty():
    polys = gpd.GeoDataFrame({"shapeID": ["p1", "p9"], "shapeName": ["A", "B"], "state": ["S", "S"],
                              "land_area_ha": [1.0, 1.0]},
                             geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs="EPSG:4326")
    layer = rice.build_layer(rice.rice_table(build()), polys)
    assert len(layer) == 2
    assert layer.set_index("shapeID").rice_yield_t_ha.isna().tolist() == [False, True]
