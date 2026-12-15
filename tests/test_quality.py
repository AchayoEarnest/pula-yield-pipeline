import duckdb

from src import clean, ingest, model, quality


def run(tmp_path, *rows):
    path = tmp_path / "crop.csv"
    path.write_text("\n".join([",".join(ingest.COLUMNS), *rows]) + "\n", encoding="utf-8")
    con = duckdb.connect()
    ingest.load_raw(con, path)
    clean.build_clean(con)
    model.build_model(con)
    return con, {r["check"].id: r["failed"] for r in quality.run_checks(con)}


def test_bad_number_is_caught(tmp_path):
    _, failed = run(tmp_path, "Kerala,KOLLAM,2000,Rabi,Rice,100,abc")
    assert failed["unparseable_number"] == 1


def test_impossible_rice_yield_is_held_out(tmp_path):
    con, failed = run(tmp_path, "Sikkim,EAST,2004,Kharif,Rice,630,9570",
                      "Sikkim,EAST,2005,Kharif,Rice,630,1000")
    assert failed["implausible_cereal_yield"] == 1
    assert con.execute("SELECT crop_year FROM pricing_yield").fetchall() == [(2005,)]


def test_missing_production_is_flagged_not_deleted(tmp_path):
    con, failed = run(tmp_path, "Kerala,KOLLAM,2000,Rabi,Rice,100,")
    assert failed["missing_production"] == 1
    assert con.execute("SELECT count(*) FROM fact_crop_yield").fetchall() == [(1,)]


def test_checks_can_be_rerun(tmp_path):
    con, failed = run(tmp_path, "Kerala,KOLLAM,2000,Rabi,Rice,100,0")
    assert {r["check"].id: r["failed"] for r in quality.run_checks(con)} == failed
