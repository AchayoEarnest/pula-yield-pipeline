# AI usage

I used Claude throughout. It produced a working draft, and I am rebuilding it step by step so that I can test, understand and explain it.


| Milestone | Where Claude helped | What I changed | How I checked it |
|---|---|---|---|
| 2. Dependencies, config | Proposed versions; wrote config.py and tests | No changes | Ran install, import check and tests (2 passed) |
| 3. Raw ingestion | Wrote ingest.py and its tests | No changes | Ran 5 tests; loaded twice, 246,091 rows each time |
| 4. Cleaning | Wrote clean.py, 01_clean.sql and tests; fixed a DuckDB query-result error in ingest.py | No changes | Ran 7 tests; built stg_crop, 246,091 rows |
| 5. Data model | Wrote model.py, 02_model.sql and tests, including unit assumptions | No changes | Ran 11 tests; built twice with identical row counts |
