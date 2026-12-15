"""Run the checks, tag flagged rows, build the pricing view and write the report."""
import logging
import sys
from pathlib import Path

import duckdb

from src import config
from src.checks import CHECKS

log = logging.getLogger(__name__)
KEY = "district_id, crop_year, season, crop"
SHOW = ["state_name", "district_name", "crop_year", "season", "crop", "area_ha", "production", "yield", "n"]


def run_checks(con: duckdb.DuckDBPyConnection) -> list[dict]:
    """Return one result per check. Rebuilds dq_flags and the pricing_yield view."""
    con.execute("CREATE OR REPLACE TABLE dq_flags (district_id VARCHAR, crop_year INTEGER, "
                "season VARCHAR, crop VARCHAR, check_id VARCHAR, hold BOOLEAN)")
    results = []
    for check in CHECKS:
        failed = con.execute(f"SELECT count(*) FROM ({check.sql})").fetchall()[0][0]
        cursor = con.execute(f"SELECT * FROM ({check.sql}) ORDER BY ALL LIMIT 3")
        names = [column[0] for column in cursor.description]
        examples = [dict(zip(names, row)) for row in cursor.fetchall()]
        if check.flag:
            con.execute(f"INSERT INTO dq_flags SELECT {KEY}, ?, ? FROM ({check.sql})",
                        [check.id, check.hold])
        results.append({"check": check, "failed": failed, "examples": examples})
    con.execute(f"""CREATE OR REPLACE VIEW pricing_yield AS
        SELECT d.state_name, d.district_name, f.* FROM fact_crop_yield f
        JOIN dim_district d USING (district_id)
        ANTI JOIN (SELECT * FROM dq_flags WHERE hold) h USING ({KEY})""")
    return results


def write_report(results: list[dict], path: Path) -> None:
    lines = ["# Data quality report", "",
             "| Check | Category | Severity | Failing rows | Action |", "|---|---|---|---:|---|"]
    for r in results:
        c = r["check"]
        lines.append(f"| {c.id} | {c.category} | {c.severity} | {r['failed']:,} | {c.action} |")
    for r in results:
        c = r["check"]
        lines += ["", f"## {c.id}", f"Rule: {c.rule}. Action: {c.action}. {c.why}", ""]
        lines += ["- " + ", ".join(f"{k}={row[k]}" for k in SHOW if k in row)
                  for row in r["examples"]] or ["No failing rows."]
    # The top three issues are written by hand after reading the results.
    top_three = config.ROOT / "src" / "top_three.md"
    if top_three.exists():
        lines += ["", top_three.read_text(encoding="utf-8")]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    config.setup_logging()
    config.REPORTS_DIR.mkdir(exist_ok=True)
    with duckdb.connect(str(config.DB_PATH)) as con:
        results = run_checks(con)
        rows = con.execute("SELECT count(*) FROM pricing_yield").fetchall()[0][0]
    write_report(results, config.REPORTS_DIR / "dq_report.md")
    for r in results:
        if r["failed"]:
            log.info("%-5s %s: %s", r["check"].severity, r["check"].id, f"{r['failed']:,}")
    log.info("Pricing-ready rows: %s", f"{rows:,}")
    blocked = [r["check"].id for r in results if r["check"].severity == "block" and r["failed"]]
    if blocked:
        sys.exit(f"Blocking checks failed: {blocked}")


if __name__ == "__main__":
    main()
