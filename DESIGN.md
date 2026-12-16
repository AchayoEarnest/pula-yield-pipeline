# Production design

**Assumption:** several partners send country files every month, each small (under 1 GB). The pricing team needs trusted, versioned tables, not real-time data.

```mermaid
flowchart LR
  P[Partners] -->|upload| L[(S3 landing<br/>immutable)]
  L -->|file event| O[Dagster run<br/>ECS Fargate]
  O --> R[(Raw<br/>Parquet)]
  R --> C1{Contract checks}
  C1 -->|fail| Q[(Quarantine)]
  C1 -->|pass| S[(Clean + model)]
  S --> C2{Model checks}
  C2 -->|fail| Q
  C2 -->|pass| G[(Published<br/>versioned release)]
  G --> A[Athena / PostGIS] --> U[Pricing team]
  Q --> N[Alerts: Slack, email]
  G --> N
```

## Orchestration
Dagster, started by a file-arrival sensor, with a daily schedule that reports any partner who is late. Its partitions (partner x delivery month) match how data arrives, backfills are built in, and checks attach to the tables they guard. Airflow would also work, and is the better choice if the company already runs it. Plain cron is enough for one file, but gives no per-partition history, retries or lineage.

## Reruns, backfills, late and corrected data
- Each delivery is stored once, keyed by partner, delivery date and file hash. A repeated file does nothing. Raw files are never edited.
- The model is a deterministic function of the raw deliveries, the code version and the mapping tables, so a rerun gives the same result. The current pipeline already rebuilds every table from the raw file in one command.
- A newer delivery wins for the same natural key (partner, country, district, year, season, crop). The older value stays in history with `valid_from` and `valid_to`. Conflicting duplicates inside one delivery are excluded, as the pipeline does today.
- A correction may be a full snapshot or a delta. This is agreed per partner, because a missing row means "deleted" only in a snapshot.
- A backfill reruns the affected partitions into a staging release, compares it with the current one, then publishes.
- District names and boundaries change, so they are versioned tables with effective dates. Each series records which boundary version it uses. The area check in this project shows why: districts later split no longer fit today's polygons.

## Quality checks and failure
1. **Contract, on arrival:** columns, encoding, types, row count within the range of earlier deliveries. Today `ingest` rejects a file whose columns differ. A failure quarantines the file and returns the report to the partner.
2. **Row level, in the clean and model steps:** fix, flag or exclude, with a reason stored per row (the `rejected` and `dq_flags` tables).
3. **Model, before publishing:** key uniqueness, referential integrity, share of excluded rows, district match rate, change in historical yields.

A blocking failure publishes nothing: consumers keep the last good release and the owner is alerted. One partner's failure does not stop the others. An override needs a named approver and a written reason. **What exists today:** the pipeline exits with an error when a blocking check fails, but it rebuilds the database in place. Building aside and swapping in only on success is the first thing I would add.

## Storage and cloud layout (AWS)
| Layer | Store | Contents |
|---|---|---|
| Landing and raw | S3, versioning on, lifecycle to cheaper tiers | Files as received, then Parquet |
| Clean and model | S3 Parquet, built with DuckDB on Fargate | Typed rows, rejects, dimensions, facts |
| Published | S3 release folders plus Glue catalog, or RDS PostGIS | `release_id` tables and district layers |

Athena suits occasional analysis. Add PostGIS when users need interactive spatial queries or enforced database keys: Athena enforces none, so the pipeline checks them.

**Rough cost drivers** (an estimate, not a quote): an always-on orchestrator and its database are the largest item, likely tens to low hundreds of USD a month; then RDS if used; then Fargate run time, Athena data scanned and S3 storage, all small at this size. People's time spent on mappings and partner questions will probably cost more than the infrastructure. Access is per partner and least privilege. Any farmer-level data would be encrypted, kept in its own bucket and kept out of logs and reports.

## Monitoring and telling consumers
- Alert on: a failed run, a blocked delivery, a late partner, and row count or match rate out of range.
- Track per release: rows in, excluded and flagged; match rate; series whose history changed.
- Each release has an ID and a change note: new years, corrected values (old and new), series whose mean yield moved more than 5%, and new check failures. It goes to the pricing team by Slack and email.
- Pricing pins a `release_id`, so a quote can be reproduced and a new release never changes it silently.

## First steps
Contract checks and versioned releases first, then orchestration, then PostGIS only if consumers need it.
