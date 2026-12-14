"""Load the crop CSV into the raw layer exactly as delivered."""
import logging
from pathlib import Path

import duckdb

from src import config

log = logging.getLogger(__name__)
COLUMNS = ["State_Name", "District_Name", "Crop_Year", "Season", "Crop", "Area", "Production"]


def load_raw(con: duckdb.DuckDBPyConnection, csv_path: Path) -> int:
    """Replace raw_crop with the file's contents, all as text. Returns the row count."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Crop file not found: {csv_path}")
    header = csv_path.open(encoding="utf-8").readline().strip().split(",")
    if header != COLUMNS:
        raise ValueError(f"Unexpected columns {header}; expected {COLUMNS}")
    con.execute(
        "CREATE OR REPLACE TABLE raw_crop AS "
        "SELECT row_number() OVER () AS _row_num, * "
        "FROM read_csv(?, header=true, all_varchar=true, delim=',', quote='\"')",
        [str(csv_path)])
    return con.execute("SELECT count(*) FROM raw_crop").fetchall()[0][0]


def main() -> None:
    config.setup_logging()
    with duckdb.connect(str(config.DB_PATH)) as con:
        rows = load_raw(con, config.CROP_CSV)
    log.info("Loaded %s rows into raw_crop", f"{rows:,}")


if __name__ == "__main__":
    main()
