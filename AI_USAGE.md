# AI usage

I used Claude throughout. It produced a working draft, and I am rebuilding it step by step so that I can test, understand and explain it.


| Milestone | Where Claude helped | What I changed | How I checked it |
|---|---|---|---|
| 2. Dependencies, config | Proposed versions; wrote config.py and tests | No changes | Ran install, import check and tests (2 passed) |
| 3. Raw ingestion | Wrote ingest.py and its tests | No changes | Ran 5 tests; loaded twice, 246,091 rows each time |
| 4. Cleaning | Wrote clean.py, 01_clean.sql and tests; fixed a DuckDB query-result error in ingest.py | No changes | Ran 7 tests; built stg_crop, 246,091 rows |
| 5. Data model | Wrote model.py, 02_model.sql and tests, including unit assumptions | No changes | Ran 11 tests; built twice with identical row counts |
| 6. Quality checks | Wrote checks.py, quality.py, tests and report; checked flagged rows with me | **My decisions:** outlier limits 5x above and 10x below the median, because very low yields can be real droughts; chose the top three issues (missing, zero, non-tonne) and wrote my own reasoning | Compared outlier counts at 3, 5 and 10; read flagged rows and the report |
