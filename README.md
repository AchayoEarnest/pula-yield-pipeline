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
