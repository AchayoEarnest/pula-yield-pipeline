"""Build the clean layer (stg_crop) from raw_crop."""
import logging
import re

import duckdb

from src import config

log = logging.getLogger(__name__)


def tidy(text: str) -> str | None:
    """Collapse whitespace and apply one casing. Blank text becomes NULL."""
    text = re.sub(r"\s+", " ", text).strip().lower()
    # Capitalise at the start and after a space, bracket, slash, '&', '-' or '.'.
    return re.sub(r"(^|[\s(/&\-.])([a-z])", lambda m: m[1] + m[2].upper(), text) or None


def build_clean(con: duckdb.DuckDBPyConnection) -> int:
    """Create stg_crop and return its row count."""
    exists = con.execute("SELECT count(*) FROM duckdb_functions() WHERE function_name = 'tidy'").fetchall()[0][0]
    if not exists:
        con.create_function("tidy", tidy, ["VARCHAR"], "VARCHAR")
    con.execute((config.ROOT / "sql" / "01_clean.sql").read_text(encoding="utf-8"))
    return con.execute("SELECT count(*) FROM stg_crop").fetchall()[0][0]


def main() -> None:
    config.setup_logging()
    with duckdb.connect(str(config.DB_PATH)) as con:
        rows = build_clean(con)
    log.info("Built stg_crop with %s rows", f"{rows:,}")


if __name__ == "__main__":
    main()
