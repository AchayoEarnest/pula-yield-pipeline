# Pula yield pipeline

A small pipeline that turns Indian district crop statistics (1997-2015) into a clean, checked yield series for pricing, joins it to district boundaries, and produces a rice yield map. Built for the Pula data engineering take-home.

## Run it
1. Get `crop_production.csv` from the Kaggle dataset "Crop Production in India" (a free Kaggle login is needed) and save it as `data/raw/crop_production.csv`. Raw data is not committed.
2. Run one command:

```bash
./run.sh
```

It creates a virtual environment, installs the pinned libraries, runs the tests, then runs the whole pipeline. The first run takes a few minutes (it installs the libraries and downloads about 13 MB of boundary files); later runs are faster.

**Needs:** Python 3.12 (3.13 also works; 3.14 does not yet have ready-made installs for some libraries), internet access on the first run, and about 600 MB of disk (most of it the libraries).

**Re-running is safe:** every step rebuilds its tables, and a second run gives identical results (checked by comparing row counts and content hashes of all tables).

## What it does
| Step | Code | Result |
|---|---|---|
| Raw layer | `src/ingest.py` | `raw_crop`: the CSV unchanged, every column as text |
| Clean layer | `src/clean.py`, `sql/01_clean.sql` | `stg_crop`: typed, tidied text, nothing dropped |
| Model | `src/model.py`, `sql/02_model.sql` | `fact_crop_yield` (primary key: district, year, season, crop), `dim_district`, `dim_crop`, `dim_season`, plus a `rejected` table with one reason per row |
| Quality | `src/checks.py`, `src/quality.py` | 17 checks (5 blocking, 12 warning), `dq_flags`, the `pricing_yield` view, `reports/dq_report.md` |
| Boundaries | `src/fetch.py` | district and state polygons (geoBoundaries, simplified) |
| Matching | `src/geo.py` | `district_match`, `reports/unmatched_districts.csv`, `reports/non_exact_matches.csv` |
| Land area check | `src/areas.py` | `reports/area_check.csv` |
| Rice layer | `src/rice.py` | `outputs/district_rice_yield.gpkg`, `reports/rice_yield_map.png` |

`src/pipeline.py` runs these in order. Yield is production divided by area, in tonnes per hectare for most crops. A `yield_unit` column says what the unit is (coconut is in nuts and some fibre crops in bales).

## Results
- 246,091 rows loaded. All stay in the fact table; none were rejected on this data. Flagged rows are held out of the `pricing_yield` view (236,348 rows are pricing-ready).
- 650 of 652 districts matched to a polygon. Two are left unmatched on purpose (see below).
- Rice yield, 2010-2014, for 573 of 735 district polygons.
- 335 of 34,821 district-seasons report more crop area than land area (explained in `reports/geo_findings.md`).
- 29 automated tests.

Read `reports/dq_report.md` (checks, severity, failing rows, examples, decisions, and the three issues that would most distort pricing) and `reports/geo_findings.md`.

## Decisions and assumptions
- **Nothing is deleted.** Problem rows are flagged, with a reason, and held out of pricing where needed. Rows that cannot form a valid key go to `rejected`.
- **Outliers:** yields more than 5x above or 10x below a series' median are flagged. The limit is wider below because very low yields can be real droughts, which is what the insurance covers.
- **Units (assumption to confirm with the data owner):** coconut in nuts, cotton lint in bales of 170 kg, jute and mesta in bales of 180 kg. Their yields are kept in their own units and are not converted.
- **Aggregate rows** (such as "Total Foodgrain") are flagged so they are not counted twice.
- **District identity:** `district_id` is a hash of state and district name, so a rename would split a history. A district code list would fix this.
- **Land areas** use an equal-area projection (EPSG:6933) and are in hectares.
- **Rice yield:** for each district and year, total production divided by total area over the seasons, then the mean over 2010-2014. "Whole Year" rows are ignored where seasonal rows exist, to avoid double counting.
- **Boundaries** come from the geoBoundaries GitHub release (simplified), not the HDX page, because that can be downloaded by script. It is the same dataset.

## District matching
Crop records are matched to district boundaries in four steps, always within the same state:
1. Exact name, ignoring accents, capitals and punctuation (570 districts).
2. A reviewed rename table, `src/district_aliases.csv` (49 districts), for renames and spelling differences such as `Hathras` / `Mahamaya Nagar`.
3. A strict fuzzy match, accepted only if it scores at least 88 and leads the runner-up by 5 points (31 districts).
4. Anything else stays unmatched, with a reason and a way to resolve it in `reports/unmatched_districts.csv`.

Two districts are left unmatched on purpose: Karbi Anglong and Warangal were split into several districts, and matching one part would be wrong. I prefer a gap on the map to a confident wrong number, so similar-looking names of different districts (for example `Hathras` and `Mathura`) are never matched automatically. Every alias and fuzzy match is listed in `reports/non_exact_matches.csv`.

## Limits
- The rename table was drafted with AI help. I spot-checked five entries against news and Wikipedia sources: three were confirmed (Hathras, Kasganj, Amroha) and two (Pauri Garhwal, Medinipur East) were not independently confirmed. The rest are unchecked. It should be reviewed against the Local Government Directory before the results are relied on.
- Boundaries are today's. Districts that were split after the data was collected do not line up exactly, which is why many crop areas exceed land area.
- The unit assumptions above are unconfirmed.
- Bale and nut yields are not converted to tonnes.
- The production design in `DESIGN.md` is a proposal and was not deployed or tested.

## What I would do next
1. Build the database aside and swap it in only when the blocking checks pass, so consumers never see a half-built release.
2. Replace the name-based district key with an official district code, and add boundaries from the data's own era.
3. Confirm units with the data owner, then convert bales to tonnes and price coconut separately.
4. Review the whole rename table against the Local Government Directory.
5. Test how much including the zero-production rows changes the risk picture.

## Time spent
About 6 hours in total, over the suggested 4. This is my own time for setting up, rebuilding, testing and understanding the work. Claude generated a first draft, and I rebuilt it step by step. My rough split is below; I did not time each part.

| Part | Hours (approx.) |
|---|---|
| Setup and environment | 1.5 |
| A: ingest and model | 1.5 |
| B: data quality | 1 |
| C: geospatial | 1.25 |
| D: design document | 0.25 |
| Review, README and final checks | 0.5 |

## AI use
See `AI_USAGE.md`. In short: I used Claude throughout. It produced a working draft, and I rebuilt it milestone by milestone so that I could test, understand and explain it. `PROGRESS.md` records the milestones.

## Layout
```
run.sh               one command to run everything
requirements.txt     pinned libraries
src/                 pipeline code
sql/                 SQL for the clean and model layers
tests/               29 tests
reports/             quality report, unmatched districts, area check, map, findings
outputs/             district rice yield layer (GeoPackage)
DESIGN.md            production design (Part D)
AI_USAGE.md          where and how AI was used
PROGRESS.md          milestone record
```