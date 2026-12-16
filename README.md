# District crop yield pipeline

Pula Data Engineer take-home: build a trustworthy district-level yield series
(production / area) from Indian crop statistics and district boundaries.

## Status
In progress. See PROGRESS.md.

## Data (not committed)
Place crop_production.csv (Kaggle, "Crop Production in India") in data/raw/.

## Setup (Python 3.12)
    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install --only-binary=:all: -r requirements.txt
    python -m pytest

## District matching
Crop records are matched to district boundaries (geoBoundaries, simplified) in four steps, always within the same state:
1. Exact name, ignoring accents, capitals and punctuation (570 districts).
2. A reviewed rename table, `src/district_aliases.csv` (49 districts), for renames and spelling differences such as `Hathras` / `Mahamaya Nagar`.
3. A strict fuzzy match, accepted only if it scores at least 88 and leads the runner-up by 5 points (31 districts).
4. Anything else stays unmatched, with a reason in `reports/unmatched_districts.csv`.

Result: **650 of 652 districts matched.** Two are left unmatched on purpose: Karbi Anglong and Warangal were split into several districts, and matching one part would be wrong.

I prefer a gap on the map to a confident wrong number, so similar-looking names of different districts (for example `Hathras` and `Mathura`) are never matched automatically. Every alias and fuzzy match is listed in `reports/non_exact_matches.csv` for review.

**Limits.** The rename table was drafted with AI help. I spot-checked five entries against news and Wikipedia sources: three were confirmed (Hathras, Kasganj, Amroha) and two (Pauri Garhwal, Medinipur East) were not independently confirmed. The rest are unchecked, so the table should be reviewed against the Local Government Directory before the results are relied on. Boundaries are current and some districts in the crop data (1997-2015) have since been renamed or split.
