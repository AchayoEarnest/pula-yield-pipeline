"""Download the district and state boundary files if they are not already present."""
import logging
import urllib.request

from src import config

log = logging.getLogger(__name__)
BASE = "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/IND"


def fetch_boundaries() -> None:
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    for level in ("ADM1", "ADM2"):
        target = config.RAW_DIR / f"geoBoundaries-IND-{level}.geojson"
        if target.exists():
            continue
        log.info("Downloading %s boundaries", level)
        part = target.with_suffix(".part")
        urllib.request.urlretrieve(f"{BASE}/{level}/geoBoundaries-IND-{level}_simplified.geojson", part)
        part.rename(target)


if __name__ == "__main__":
    config.setup_logging()
    fetch_boundaries()
