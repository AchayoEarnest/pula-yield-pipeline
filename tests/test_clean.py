import duckdb

from src import clean, ingest


def test_tidy_text():
    assert clean.tidy("  SOUTH   ANDAMANS ") == "South Andamans"
    assert clean.tidy("Cotton(lint)") == "Cotton(Lint)"
    assert clean.tidy("   ") is None


def test_clean_layer_types_values_and_keeps_every_row(tmp_path):
    path = tmp_path / "crop.csv"
    path.write_text(",".join(ingest.COLUMNS)
                    + "\nKerala,KOLLAM,2000,Kharif     ,Rice,100,\n"
                    + "Kerala,KOLLAM,2001,Rabi,Rice,abc,5\n", encoding="utf-8")
    con = duckdb.connect()
    ingest.load_raw(con, path)
    assert clean.build_clean(con) == 2
    assert clean.build_clean(con) == 2  # safe to rerun
    rows = con.execute("SELECT district_name, crop_year, season, area_ha, production "
                       "FROM stg_crop ORDER BY crop_year").fetchall()
    assert rows == [("Kollam", 2000, "Kharif", 100.0, None),
                    ("Kollam", 2001, "Rabi", None, 5.0)]
