# AI usage

I used Claude throughout. It produced a working draft, and I am rebuilding it step by step so that I can test, understand and explain it.


| Milestone | Where Claude helped | What I changed | How I checked it |
|---|---|---|---|
| 1. Setup | Structure, commands, first documents | No changes to the proposed text | Listed the folders; confirmed ignore rules with git check-ignore |
| 2. Dependencies, config | Proposed versions; wrote config.py and tests | No changes | Ran install, import check and tests (2 passed) |
| 3. Raw ingestion | Wrote ingest.py and its tests | No changes | Ran 5 tests; loaded twice, 246,091 rows each time |
| 4. Cleaning | Wrote clean.py, 01_clean.sql and tests; fixed a DuckDB query-result error in ingest.py | No changes | Ran 7 tests; built stg_crop, 246,091 rows |
| 5. Data model | Wrote model.py, 02_model.sql and tests, including unit assumptions | No changes | Ran 11 tests; built twice with identical row counts |
| 6. Quality checks | Wrote checks.py, quality.py, tests and report; checked flagged rows with me | **My decisions:** outlier limits 5x above and 10x below the median, because very low yields can be real droughts; chose the top three issues (missing, zero, non-tonne) and wrote my own reasoning | Compared outlier counts at 3, 5 and 10; read flagged rows and the report |
| 7. District matching | Wrote fetch.py, geo.py, the alias table and tests; looked up the five renames I asked about | **My decision:** I agreed to leave Hathras unmatched instead of matching it to Mathura, because they are different districts and showing Hathras' yield on the wrong district would mislead; a gap is better than a confident wrong number | 24 tests pass; 650 of 652 matched; spot-checked 5 aliases: 3 confirmed from news and Wikipedia sources, 2 (Pauri Garhwal, Medinipur East) not independently confirmed |
| 8. Areas, rice layer, map | Wrote areas.py, rice.py, tests and the findings file; ran the checks on my data | **My conclusion:** Mahbubnagar's crop area is nearly 3x its land area because the crop records describe the larger district from before its 2016 split, while the boundary file shows today's smaller polygon; I checked that it was reorganised in October 2016 (Narayanpet followed in 2019) | 28 tests pass; 573 of 735 polygons have a rice yield; 335 of 34,821 district-seasons flagged; looked at the map; the other flagged districts are not individually checked |
| 9. Design document | Drafted DESIGN.md; I asked that it match what the code really does, so it says plainly that the pipeline rebuilds in place and does not yet swap on success | Committed as drafted; I did not make changes. It is a proposal, not something I built or tested | Counted words (795, about two pages); the design is not deployed |
| 10. Final review | Wrote run.sh, pipeline.py, the resolution column and the README; ran the whole pipeline twice on its own copy and checked that every table was identical | Gave my own time spent (about 6 hours); reviewed the README wording | I ran ./run.sh from a fresh clone of the GitHub repository: 29 tests passed and the pipeline finished with the same numbers as my working copy (about 6 minutes, mostly a slow boundary download) |
