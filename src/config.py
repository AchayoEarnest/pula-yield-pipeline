"""Project paths and logging, defined once for the whole pipeline."""
import logging
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# PULA_DATA_DIR lets another machine keep data elsewhere without code changes.
DATA_DIR = Path(os.environ.get("PULA_DATA_DIR", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
DB_PATH = DATA_DIR / "warehouse.duckdb"
CROP_CSV = RAW_DIR / "crop_production.csv"
REPORTS_DIR = ROOT / "reports"
OUTPUTS_DIR = ROOT / "outputs"


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
