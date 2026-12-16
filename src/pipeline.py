"""Run the whole pipeline, in dependency order. Stops at the first failing step."""
import logging
import time

from src import areas, clean, config, fetch, geo, ingest, model, quality, rice

log = logging.getLogger(__name__)

# Order matters: each step reads what the previous ones wrote.
STEPS = [
    ("ingest: raw layer", ingest.main),
    ("clean: typed and tidied layer", clean.main),
    ("model: fact and lookup tables", model.main),
    ("quality: checks, flags, pricing view, report", quality.main),
    ("fetch: boundary files", fetch.fetch_boundaries),
    ("geo: district matching", geo.main),
    ("areas: land area check", areas.main),
    ("rice: layer and map", rice.main),
]


def main() -> None:
    config.setup_logging()
    for name, step in STEPS:
        started = time.time()
        log.info("== %s", name)
        step()
        log.info("   done in %.1fs", time.time() - started)
    log.info("Pipeline finished. Outputs: outputs/ and reports/")


if __name__ == "__main__":
    main()
