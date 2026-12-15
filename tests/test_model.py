import duckdb
import pytest

from src import clean, ingest, model

ROWS = [
    "Kerala,KOLLAM,2000,Kharif     ,Rice,100,250",
    "Kerala,KOLLAM,2000,Kharif     ,Rice,100,250",  # exact duplicate
    "Kerala,KOLLAM,2001,Rabi,Rice,100,200",
    "Kerala,KOLLAM,2001,Rabi,Rice,100,900",         # conflicts with the row above
    "Kerala,KOLLAM,2002,Rabi,Rice,0,5",             # no area
    "Kerala,KOLLAM,2003,Rabi,Rice,10,",             # no production
    "Kerala,KOLLAM,2003,Whole Year,Coconut ,10,90000",
]


@pytest.fixture
def con(tmp_path):
    path = tmp_path / "crop.csv"
    path.write_text("\n".join([",".join(ingest.COLUMNS), *ROWS]) + "\n", encoding="utf-8")
    connection = duckdb.connect()
    ingest.load_raw(connection, path)
    clean.build_clean(connection)
    model.build_model(connection)
    return connection


def test_bad_rows_are_rejected_with_a_reason(con):
    reasons = dict(con.execute("SELECT reason, count(*) FROM rejected GROUP BY 1").fetchall())
    assert reasons == {"exact_duplicate": 1, "conflicting_duplicate": 2, "invalid_area": 1}


def test_yield_and_unit(con):
    rows = con.execute("SELECT crop, yield, yield_unit FROM fact_crop_yield "
                       "ORDER BY crop, crop_year").fetchall()
    assert rows == [("Coconut", 9000.0, "nuts/ha"),
                    ("Rice", 2.5, "tonnes/ha"),
                    ("Rice", None, "tonnes/ha")]


def test_primary_key_is_enforced(con):
    with pytest.raises(duckdb.ConstraintException):
        con.execute("INSERT INTO fact_crop_yield SELECT * FROM fact_crop_yield")


def test_rebuilding_gives_the_same_result(con):
    query = "SELECT * FROM fact_crop_yield ORDER BY ALL"
    first = con.execute(query).fetchall()
    model.build_model(con)
    assert con.execute(query).fetchall() == first
