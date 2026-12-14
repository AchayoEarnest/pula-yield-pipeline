import duckdb
import pytest

from src import ingest

HEADER = ",".join(ingest.COLUMNS)


def write(tmp_path, text):
    path = tmp_path / "crop.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_values_are_kept_as_text_with_padding(tmp_path):
    path = write(tmp_path, HEADER + "\nKerala,KOLLAM,2000,Kharif     ,Rice,100,\n")
    con = duckdb.connect()
    ingest.load_raw(con, path)
    row = con.execute("SELECT Season, Crop_Year, Production FROM raw_crop").fetchone()
    assert row == ("Kharif     ", "2000", None)


def test_loading_twice_does_not_duplicate(tmp_path):
    path = write(tmp_path, HEADER + "\nKerala,KOLLAM,2000,Rabi,Rice,1,2\n")
    con = duckdb.connect()
    assert ingest.load_raw(con, path) == 1
    assert ingest.load_raw(con, path) == 1


def test_unexpected_columns_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        ingest.load_raw(duckdb.connect(), write(tmp_path, "a,b\n1,2\n"))
