# AI usage


| Milestone | Where Claude helped | What I changed | How I checked it |
|---|---|---|---|
| 2. Dependencies, config | Proposed versions; wrote config.py and tests | No changes | Ran install, import check and tests (2 passed) |
| 3. Raw ingestion | Wrote ingest.py and its tests | No changes | Ran 5 tests; loaded twice, 246,091 rows each time |
| 4. Cleaning | Wrote clean.py, 01_clean.sql and tests; fixed a DuckDB query-result error in ingest.py | No changes | Ran 7 tests; built stg_crop, 246,091 rows |
