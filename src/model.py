"""Build the dimensions and the fact table from stg_crop."""
import logging

import duckdb

from src import config

log = logging.getLogger(__name__)


def build_model(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """Rebuild the model and return row counts per table."""
    con.execute((config.ROOT / "sql" / "02_model.sql").read_text(encoding="utf-8"))
    tables = ("fact_crop_yield", "rejected", "dim_district", "dim_crop", "dim_season")
    return {t: con.execute(f"SELECT count(*) FROM {t}").fetchall()[0][0] for t in tables}


def main() -> None:
    config.setup_logging()
    with duckdb.connect(str(config.DB_PATH)) as con:
        for table, rows in build_model(con).items():
            log.info("%s: %s rows", table, f"{rows:,}")


if __name__ == "__main__":
    main()
