---
name: data-engineering-and-analytics
description: "Build and run data pipelines and the analytics on top of them: batch and streaming ingestion, ETL/ELT, dbt models, Airflow DAGs, Spark jobs, data quality tests and contracts, event tracking plans and KPI dashboards. Use when the user says build a pipeline, write a dbt model, schedule a DAG, speed up a Spark job, add data quality checks, design a tracking plan, define KPIs or lay out a dashboard. Do not use for database schema design, SQL query tuning or migrations (data-modeling-and-databases), for ML training or serving (ai-ml-engineering), or for chart-library styling alone."
kind: domain-merged
purpose: build-and-integrate
stack: data-sql
license: "CC-BY-4.0"
source: curated-consolidation
merged_from_count: 8
---

# Data Engineering and Analytics

One path from a source system to a number someone trusts: agree the contract, ingest incrementally and idempotently, transform in tested layers, orchestrate with retries and alerts, tune only what is measured to be slow, and put only decision-bearing metrics on the dashboard. Merged from eight skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Designing or changing a batch or streaming pipeline (ETL, ELT, lakehouse, CDC).
- Writing dbt models, tests, sources, macros or incremental strategies.
- Writing, testing or debugging Airflow (or Prefect, Dagster) DAGs.
- Diagnosing or tuning a slow or failing Spark job.
- Adding data quality checks, freshness monitoring or data contracts.
- Designing an analytics tracking plan: events, properties, conversions, UTMs.
- Choosing KPIs and laying out a dashboard for a named audience.

**Do not use when:**
- The task is a table schema, index, query plan or migration: use data-modeling-and-databases.
- The task is model training, feature stores for ML or model serving: use ai-ml-engineering.
- Only a chart's look or library is in question (seaborn, plotly, d3): open its entry in `REFERENCES.md`.
- A vendor platform has its own manual (Monte Carlo, Segment, Snowflake): open its entry in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Contract first.** Name each source, its owner, schema, freshness SLA and the downstream consumer before writing code. A pipeline without a stated consumer has no definition of correct.
2. **Idempotent, atomic, incremental.** Running a task twice gives the same result; a task succeeds or fails whole; each run processes only new or changed data, keyed by a watermark or partition, never by "now".
3. **Validate at the edges.** Check source data before transforming it and check outputs before they reach a production sink. Invalid records go to a dead-letter location with the reason, not into the bin.
4. **Layers, not one big query.** Sources, then staging (one-to-one with the source, light cleaning), then intermediate, then marts (facts and dimensions). Clean once, reuse everywhere.
5. **Measure before tuning.** Read the Spark UI, the query profile or the task timings first; change one setting at a time and compare against the baseline.
6. **Track for decisions.** Every event and every KPI maps to a decision someone will take. If no decision depends on it, do not collect it or chart it.
7. **Fix the signal before the dashboard.** Do not redesign a dashboard on top of tracking that double-fires, drops events or miscounts conversions.
8. **Protect personal data.** Least-privilege access, masking where possible, consent before tracking where the law requires it, and no personal data in event properties or logs. Credentials come from environment variables or a secret store.
9. **No invented numbers.** Thresholds, sizes and targets are configuration to be tuned on this data, not facts; do not quote speed-ups or quality gains that were not measured, with N stated.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Define sources, consumers and SLAs.** Record volume, latency need (batch or streaming), freshness SLA, the consumer and the decision it supports, and the personal data involved. Choose the pattern: ETL, ELT, Lambda (batch plus speed layer), Kappa (stream only) or lakehouse.
*Exit:* a written contract per source and a named pattern with the reason.

**Phase 2: Ingest.** Batch: incremental loads keyed on a watermark column, retries with exponential backoff, schema validation, a dead-letter queue for invalid rows, and metadata columns (`_extracted_at`, `_source`). Streaming: consumer offsets committed only after the write succeeds (inside the same transaction where the platform supports it), windowed aggregations, and a replay path. Make every external write idempotent (merge or upsert on a key) so a retry cannot duplicate.
*Exit:* a rerun of the same window produces no duplicates and the dead-letter location is checked.

**Phase 3: Transform.** In dbt: declare sources with freshness checks; staging models named `stg_<source>__<entity>`, intermediate `int_`, marts `dim_` and `fct_`; reuse logic through macros; no hard-coded dates (use variables). Choose an incremental strategy deliberately: `merge` with a `unique_key` for updates, `delete+insert` or `insert_overwrite` by partition for append-heavy facts, and handle late-arriving rows with a look-back window. Rebuild with `--full-refresh` when the logic changes. Run in a development target, never against production.
*Exit:* `dbt build` (or the equivalent) passes in development for the changed models and their downstream.

**Phase 4: Test data quality.** Cover the dimensions that matter for the consumer: completeness (not null), uniqueness, validity (accepted values, ranges), consistency (relationships, cross-column rules) and timeliness (freshness). Use dbt schema tests for structure, custom generic or singular tests for business rules, and a validation framework (for example Great Expectations) or data contracts for sources owned by other teams. Prefer baselines over fixed thresholds for volume checks. Route failures to an alert with an owner; treat repeated warnings as failures in waiting.
*Exit:* each critical column and each business rule the consumer relies on has a test, and a deliberately broken fixture makes at least one test fail.

**Phase 5: Orchestrate.** Keep DAG files thin: import logic from modules, no heavy work at parse time, no global state. Use the scheduler's logical date macros instead of the wall clock. Set retries with backoff, task timeouts and failure callbacks; run sensors in reschedule mode so they free workers. Decide `catchup` explicitly. Avoid `depends_on_past` unless ordering truly requires it. Test DAGs: they import without errors, have no cycles, and carry the expected tasks and defaults.
*Exit:* the DAG test suite passes and a forced task failure triggers a retry and then an alert.

**Phase 6: Store and tune.** Use columnar formats (Parquet, Delta, Iceberg) with compression; partition on the columns queries filter by and avoid partitions so small that file counts explode; compact small files and expire old snapshots on a schedule. For Spark: enable adaptive query execution, broadcast small tables in joins, fix skew (salting, or let AQE split skewed partitions), cache only DataFrames reused more than once and unpersist them, prefer built-in functions to Python UDFs, never `collect()` large data, and test existence with `isEmpty()` or `take(1)` instead of `count()`. Right-size shuffle partitions and executor memory from the observed spills and GC time.
*Exit:* a before-and-after measurement (job duration, shuffle size, spill) on the same input and cluster configuration.

**Phase 7: Instrument and track (product and marketing analytics).** Start from the business questions, then define events as meaningful state changes named `object_action[_context]` in lowercase (for example `signup_completed`). Group them as exposure, intent, completion and system events; carry context in properties, not in event names. Define conversions as irreversible progress (signup, purchase, booking), never as page views or clicks, and document whether each counts once per session or every time. Keep UTMs lowercase, consistent and documented centrally. Validate in real time, across browsers and devices and under each consent state, and look for double firing, missing properties, broken attribution and personal data leaking into events.
*Exit:* a tracking plan table (event, description, properties, trigger, decision supported) and a conversions table (conversion, event, counting rule, owner), both validated against live or staging traffic.

**Phase 8: Define KPIs and build the dashboard.** Pick the level first: strategic (executives, monthly or quarterly), tactical (managers, weekly) or operational (teams, real time or daily). Each KPI is specific, measurable, tied to a goal, has a target and an owner, and has its calculation documented next to it (keep the SQL in version control). Lead with a few headline KPIs, each with a comparison (target, prior period, trend), then allow drill-down to detail. Match refresh rate to how often the metric can change. Do not use 3D charts, do not rely on colour alone to mean good or bad, and leave white space.
*Exit:* every tile names its decision, definition, source table and refresh, and the numbers reconcile with a direct query on the mart.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Pipeline produced duplicates after a retry | Check the write mode: replace appends with merge or partition overwrite on a key | Idempotency belongs in the sink, not in hoping the task runs once |
| Late or out-of-order data | Incremental model with a look-back window, or an event-time watermark in the stream | Decide how late is too late and route the rest to a backfill |
| Source schema changed | Fail the contract check loudly, then evolve staging; keep marts stable | Never let a type change flow silently into facts |
| One Spark task runs far longer than the rest | Data skew: inspect key distribution, then salt or rely on AQE skew joins | More executors rarely fix skew |
| Spark job spills or hits GC pauses | Look at the stage memory metrics, then adjust partitions or executor memory | Change one setting per run |
| Airflow sensor blocks worker slots | Switch it to reschedule mode or a deferrable sensor | Add a timeout so it cannot wait for ever |
| Backfill of historical runs | Run with explicit logical dates and confirm tasks are idempotent first | Check `catchup` before re-enabling a paused DAG |
| Stakeholders distrust a number | Trace it from the tile to the mart to the source and compare counts at each layer | Usually a definition or counting-rule mismatch, not a bug |
| Conversion count jumps overnight | Check for double firing and a tracking release before reading it as growth | Validate against back-end records |
| Too many tiles, nobody uses the dashboard | Ask which decision each tile serves and remove the ones with none | Move detail behind drill-down |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Materialising the staging layer | `data-engineering-data-pipeline`: staging uses incremental materialisation with deduplication | `dbt-transformation-patterns`: staging is one-to-one with the source with light cleaning, configured as views | Default staging to views; make a staging model incremental only when its source is too large to rescan on each run, and then deduplicate there. | Views keep staging cheap and always current; incremental staging adds state that must be maintained and full-refreshed. |
| How much to test | `dbt-transformation-patterns`: test aggressively (not null, unique, relationships) | `data-quality-frameworks`: do not test everything; focus on critical columns | Test every primary key for uniqueness and not null, every foreign key for relationships, and every column a consumer's decision depends on; add others when an incident shows a gap. | Blanket tests create alert noise that gets ignored; key and consumer-critical tests catch the failures that matter. |
| Partition and file size | `spark-optimization`: right-size partitions to 128 to 256 MB | `data-engineering-data-pipeline`: keep storage partitions above 1 GB and Parquet files at 512 MB to 1 GB | These are different layers: in-memory task partitions for Spark and on-disk table partitions and files. Treat both figures as starting points and tune each from measured task times, spills and file counts. | Neither member gives a measurement; the right size depends on the cluster, the engine and the query pattern. |
| When to switch a dbt model to incremental | `dbt-transformation-patterns`: use incremental for tables over 1M rows | `data-engineering-data-pipeline`: choose the incremental strategy from the update pattern (merge or delete+insert) | Switch when a full rebuild no longer fits the run window or cost budget, then choose the strategy from how rows change. | A row count is a weak proxy; rebuild time, cost and update pattern decide. |
| Order of work on analytics | `kpi-dashboard-design`: start from KPI selection and dashboard layout | `analytics-tracking`: do not optimise dashboards without first fixing instrumentation | Audit the tracking and conversion definitions first; design the dashboard only on signals that pass validation. | A well-laid-out dashboard over broken events produces confident wrong decisions. |
| Headline KPI count | `kpi-dashboard-design` (hierarchy): 4 to 6 headline KPIs | `kpi-dashboard-design` (best practices): limit to 5 to 7 KPIs | No fixed count: show the KPIs tied to the audience's decisions and move the rest behind drill-down. | The member contradicts itself and neither figure was measured. |

Removed while merging: `analytics-tracking`'s 0 to 100 "Measurement Readiness" score, its category weights and verdict bands (unvalidated weights; replaced by the Phase 7 exit check); `data-engineering-data-pipeline`'s fixed file-size and partition-size figures as rules; `spark-optimization`'s fixed memory breakdown, and its pointer to a `resources/implementation-playbook.md` that does not exist in its folder; `kpi-dashboard-design`'s "red means bad, green means good" colour rule, which fails readers with colour-vision deficiency; `data-engineer`'s product-version claims, which were not checked.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| dbt sources, staging, intermediate, mart, macro and incremental examples | `skills/3. Data-AI/Data Engineering/dbt-transformation-patterns/resources/implementation-playbook.md` | manual |
| Airflow TaskFlow, dynamic DAGs, branching, sensors, error handling and DAG tests | `skills/6. Infrastructure/DevOps/airflow-dag-patterns/resources/implementation-playbook.md` | manual |
| Great Expectations suites, custom dbt tests and data contract examples | `skills/3. Data-AI/Data Engineering/data-quality-frameworks/resources/implementation-playbook.md` | manual |
| KPI SQL (MRR and others), dashboard layouts and a Streamlit example | `skills/1. Architecture/Decision Making/kpi-dashboard-design/resources/implementation-playbook.md` | manual |
| Spark join, caching, shuffle, format and configuration code | `skills/3. Data-AI/Data Engineering/spark-optimization/SKILL.md` | manual |
| Ingestion, Delta Lake and Iceberg, monitoring and cost notes | `skills/6. Infrastructure/DevOps/data-engineering-data-pipeline/SKILL.md` | manual |
| Platform catalogue across AWS, Azure and GCP data services | `skills/6. Infrastructure/Cloud/data-engineer/SKILL.md` | manual |
| Event taxonomy, GA4 and GTM notes, tracking plan template | `skills/3. Data-AI/Other/analytics-tracking/SKILL.md` | manual |

Every other skill assigned to this domain is listed in `REFERENCES.md` in this folder, with what to use it for.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members come from Agentic Awesome Skills by sickn33 (https://github.com/sickn33/agentic-awesome-skills). Changes: rewritten and merged, unmeasured figures removed.

| Member Slug | Repo Path | Licence | Role |
|---|---|---|---|
| `data-engineer` | `skills/6. Infrastructure/Cloud/data-engineer` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `data-engineering-data-pipeline` | `skills/6. Infrastructure/DevOps/data-engineering-data-pipeline` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `dbt-transformation-patterns` | `skills/3. Data-AI/Data Engineering/dbt-transformation-patterns` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `airflow-dag-patterns` | `skills/6. Infrastructure/DevOps/airflow-dag-patterns` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `data-quality-frameworks` | `skills/3. Data-AI/Data Engineering/data-quality-frameworks` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `spark-optimization` | `skills/3. Data-AI/Data Engineering/spark-optimization` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `analytics-tracking` | `skills/3. Data-AI/Other/analytics-tracking` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `kpi-dashboard-design` | `skills/1. Architecture/Decision Making/kpi-dashboard-design` | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
