---
name: data-modeling-and-databases
description: "Choose a database for a workload; design or review a relational schema (keys, types, constraints, indexes, partitions); model a Cassandra or DynamoDB table from its access patterns; diagnose and tune a slow query with EXPLAIN; plan a schema or data migration that runs without downtime and can be rolled back. Use when the user says schema, table design, ERD, index, slow query, EXPLAIN, N+1, migration, ALTER TABLE, which database, Postgres, SQL or NoSQL modelling. Do not use for ETL pipelines, dbt, Spark or dashboards (data-engineering-and-analytics), or vendor platform set-up such as Neon or ClickHouse (see REFERENCES.md)."
kind: domain-merged
purpose: architect-and-model
stack: data-sql
license: CC-BY-4.0
source: curated-consolidation
merged_from_count: 8
---

# Data Modeling and Databases

One method for the data layer: start from the access patterns, pick the store that fits them, model so the database enforces the invariants, index only for real queries, prove every performance change with a plan, and change live schemas in reversible steps. Merged from eight database design, tuning and migration skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Choosing a database or storage model (relational, embedded, serverless, key-value, wide-column) for a new or changing workload.
- Designing or reviewing tables: keys, data types, constraints, relationships, indexes, partitioning, row-level security.
- Modelling a distributed NoSQL store (Cassandra, ScyllaDB, DynamoDB) query-first.
- A query, endpoint or job is slow and the database is the suspect: plans, indexes, N+1, locking.
- Planning or writing a schema or data migration, including zero-downtime changes and rollback.

**Do not use when:**
- The work is pipelines, ETL or ELT, dbt, Spark, warehousing jobs or dashboards: the data-engineering-and-analytics domain.
- The slowness is not yet localised to the database: start with `debug-and-diagnose`.
- The task is operating one vendor's platform (Neon branching, ClickHouse, LibreOffice Base, Prisma or Drizzle specifics): use the vendor skill in `REFERENCES.md`. `using-neon` there is needs-review and may be read but not copied.
- Database security hardening beyond schema-level controls (RLS, privileges): the application-security domain.

## Core Principles & Behavioural Rules

1. **Access patterns first.** Before any schema or technology choice, list the entities, the queries and writes the application will run, their frequency, and the stated scale and consistency needs. Ask when they are unknown; do not invent scale targets.
2. **Choose by context, not habit.** Do not default to one database. A single-node relational database, an embedded database, or a distributed store each fits some workloads; state the trade-off for the one chosen.
3. **Let the database enforce invariants.** Primary keys on reference tables, `NOT NULL` wherever a value is required, foreign keys with an explicit `ON DELETE` action, `CHECK` and `UNIQUE` constraints for business rules. Application checks are a second line, not the first.
4. **Index for queries that exist.** Every index serves a named query; every index also slows writes. Index foreign-key columns explicitly where the engine does not.
5. **Measure before and after.** No tuning claim without a plan (`EXPLAIN`, and `EXPLAIN ANALYZE` where running the query is safe) or a timing taken before and after the change, with the data size it ran on.
6. **Never break a live schema in one step.** Expand, migrate, contract, with a deploy between steps that remove or rename anything in use.
7. **Every migration has a way back.** A tested `down` or a restore path, a backup before destructive DDL, and a staging run against realistic data volume.
8. **Recommend, then act.** Design and plan freely; modify files, run DDL or execute migrations only when the user asks. Never run destructive statements against production from an agent session.

## Standard Workflow

**Step 1: Capture requirements.** Entities, access patterns (reads and writes, with filters, sort orders and joins), volume and growth as the user states them, latency needs, consistency needs, retention, and the deployment environment.
*Exit:* an access-pattern list the user has seen; unknowns marked as assumptions.

**Step 2: Choose the store.** Map the patterns to a model: full relational features and ad-hoc queries point to a relational database; embedded or single-user local data to an embedded one such as SQLite; predictable key-based access at high scale with horizontal growth to a key-value or wide-column store; vector search can live inside a relational database with an extension. Name what the choice gives up (joins, strong consistency, single-writer limits, operational load).
*Exit:* one recommendation with its trade-offs and the alternative considered.

**Step 3: Model the schema.**
- *Relational:* normalise to third normal form first; denormalise only where a measured read path needs it, and say how the copy stays consistent. Default surrogate key `BIGINT GENERATED ALWAYS AS IDENTITY`; use a time-ordered UUID when IDs are created on many nodes or exposed outside the system. Types: `TIMESTAMPTZ` for event time, `NUMERIC` for money (never float), `TEXT` with a `CHECK` length limit rather than `VARCHAR(n)`, `BOOLEAN NOT NULL` unless tri-state is real. Keep core relations in columns and use `JSONB` (indexed with GIN) only for optional, variable attributes. Many-to-many goes through a junction table, not an array.
- *Query-first NoSQL:* design one table or index per access pattern; pick a high-cardinality partition key so traffic spreads; use the clustering or sort key for range reads; duplicate data to serve each pattern and decide how copies stay consistent; bucket any partition that can grow without bound.
*Exit:* DDL or a table design, each table tied to the access patterns it serves.

**Step 4: Plan indexes.** For each access pattern, name the index that serves it: B-tree for equality, ranges and sorts; composite indexes ordered by how queries use them (equality columns first, range or sort columns last); covering (`INCLUDE`) indexes for hot read paths; partial indexes for hot subsets; expression indexes where the query uses the same expression; GIN for JSONB, arrays, full text and trigram search; GiST for ranges, geometry and exclusion constraints; BRIN for very large tables whose physical order follows the indexed column. Drop indexes no query uses.
*Exit:* an index list where every entry names its query.

**Step 5: Tune a slow query (when one exists).** Capture the query, its parameters and the data size. Read the plan: sequential scans on large tables, estimated rows far from actual rows, sorts or hashes spilling to disk, nested loops over large inputs. Fix in this order: missing or wrong index; selecting only needed columns; rewriting the query (sargable predicates, no function on an indexed column without a matching expression index, no implicit type conversion, pagination in the database); N+1 patterns replaced by a join, eager loading or batched loads; refreshed statistics (`ANALYZE`). Only then consider caching or schema change. Re-run the plan after each change.
*Exit:* before and after plans or timings on the same data, with the change that made the difference.

**Step 6: Plan the migration.** Classify each change as additive or breaking. Additive changes ship alone. Breaking changes use expand, migrate, contract: add the new structure; dual-write or backfill in batches; switch reads in a deploy; remove the old structure in a later deploy. Build large indexes without blocking writes (`CREATE INDEX CONCURRENTLY` in PostgreSQL, outside a transaction). Wrap each step in a transaction where the engine supports transactional DDL. Write the rollback for every step, make data migrations idempotent, and run the whole sequence on staging with realistic volume first.
*Exit:* an ordered list of steps, each with its deploy point, its rollback and its validation query.

**Step 7: Hand over.** Deliver the DDL or migration files, the index rationale, the plans or timings, the assumptions from Step 1, and the decisions with the alternatives rejected.
*Exit:* a reviewer can trace every table and index back to an access pattern.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Greenfield app, requirements vague | Ask about deployment, query complexity, edge or serverless needs, vector search and global distribution before choosing | A small app may need no server database at all |
| Choosing an ORM or query builder | Weigh deployment target (edge bundle size), schema-first vs SQL-first, migrations tooling and the language ecosystem | See the ORM selection notes in the Reference Layer |
| N+1 queries from an ORM | Log the SQL the ORM emits for one request; replace per-row loads with a join, eager loading or a batched `IN` load (DataLoader for GraphQL) | Confirm with the query count, not by reading code |
| Update-heavy table | Separate hot and cold columns; avoid updating indexed columns; leave page free space (`fillfactor`) so updates can stay on-page | PostgreSQL MVCC leaves dead rows on update; vacuum must keep up |
| Insert-heavy or bulk load | Few indexes; multi-row `INSERT` or `COPY`; drop and rebuild indexes around a large one-off load; unlogged staging tables for rebuildable data | A natural composite key can replace a surrogate key here |
| Upserts | A unique index exactly matching the conflict target; update only changed columns; `DO NOTHING` when no update is needed | Partial indexes do not satisfy `ON CONFLICT` |
| Very large, time-ordered tables | Declarative range partitioning on the column every query filters by; include the partition key in primary and unique keys | Partition when queries or retention jobs consistently use the key, not by row count alone |
| Multi-tenant row access | Row-level security policies plus an index on the tenant column | Test policies with a non-owner role |
| Distributed transactions across services | Prefer a saga with compensating actions and idempotent steps over two-phase commit | State the consistency each read can tolerate |
| Changing a column's type or name in production | Expand-contract across deploys, never add-copy-drop in one migration | Backfill in batches; validate counts before contract |
| Unique constraint with nullable columns | Decide whether NULLs may repeat; in PostgreSQL 15 and later `NULLS NOT DISTINCT` forbids duplicates | `CHECK` passes NULL; pair it with `NOT NULL` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Plan for scale from the start | `database-architect`: plan for scale from day one, with caching, sharding and replication in the design | `postgresql`, `database-design`: normalise first, denormalise only for measured reads; a simple app may need only SQLite | Design for the access patterns and the scale the user states; add caching, sharding or replicas when a measurement or a stated target needs them | Speculative scale features add operational cost and consistency risk without evidence they are needed |
| Default primary key | `database-design`: UUID for distributed systems and security, auto-increment for simple apps | `postgresql`: `BIGINT` identity by default, UUID only when global uniqueness or opacity is needed | `BIGINT` identity by default; a time-ordered UUID when IDs are generated on several nodes or exposed publicly | Identity keys are smaller and insert in order; time-ordered UUIDs keep that locality when a UUID is required |
| Composite index column order | `database-design`: equality first, range last, most selective first | `postgresql`: leftmost-prefix rule, most selective or most filtered first | Order by how the queries filter and sort (equality, then range or sort); use selectivity only to break ties; confirm with the plan | An index whose leading column the query does not constrain is not used, however selective that column is |
| Modelling method | `postgresql`: model entities and normalise to 3NF | `nosql-expert`: model the queries first and duplicate data per access pattern | Relational stores: entities and normalisation; distributed key-value or wide-column stores: query-first | Each method fits its engine; a query-first relational schema loses ad-hoc queries, a normalised Cassandra schema needs joins it cannot do |
| Leading-wildcard search | `sql-optimization-patterns`: `LIKE '%abc'` cannot use an index | `postgresql`: a trigram (`pg_trgm`) GIN index accelerates `LIKE '%pattern%'` | A B-tree cannot serve a leading wildcard; in PostgreSQL a trigram GIN index can; elsewhere use the engine's full-text or n-gram index | Both are true for different index types; the member statements only conflict when the index type is left unstated |
| When to cache | `database-optimizer`: implement comprehensive caching for expensive and frequent reads | `database-design`: caching comes after indexes, column selection, joins and pagination | Fix indexes and queries first; cache only a measured hot path, with an invalidation rule written down | A cache over a bad query hides the fault and adds a consistency problem |
| Renaming or retyping a column | `database-migration`: add, copy, drop and rename inside one migration | `database-design`, `database-migrations-sql-migrations`: expand, migrate data in batches, contract after the code deploys | Expand-contract across separate deploys | Running code still reads the old column while a one-step migration drops it |
| Adding a required column with a default | `database-migration`: add it `NOT NULL` with a default in one step | `database-design`: add nullable, backfill, then set `NOT NULL` | One step only where the engine adds a constant default without rewriting the table (the `postgresql` member states PostgreSQL does, and that volatile defaults such as `now()` rewrite it); otherwise the three-step path | A table rewrite holds a lock for the whole table and blocks writes |
| Routine maintenance | `sql-optimization-patterns` (playbook): run `VACUUM FULL` and rebuild indexes as regular maintenance | `postgresql`: vacuum reclaims dead rows as part of normal MVCC upkeep | Rely on autovacuum and `ANALYZE`; use `VACUUM FULL` or a rebuild only for measured bloat, in a maintenance window | `VACUUM FULL` takes an exclusive lock and rewrites the table, which is an outage on a live table |

Removed while merging: `database-optimizer`'s and `database-migration`'s pointers to playbooks, references, assets and scripts that do not exist in their folders; `nosql-expert`'s fixed partition-size threshold; `postgresql`'s row-count threshold for partitioning; `database-design`'s dated "(2025)" headings and its marketing phrases about vendors (latency, free tiers); the batch size and sleep interval in `database-migrations-sql-migrations`'s backfill example, which were illustrations, not tested values.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| PostgreSQL types, constraints, index types, partitioning, JSONB, gotchas | `skills/3. Data-AI/Database/postgresql/SKILL.md` | manual |
| Database selection decision tree | `skills/3. Data-AI/Database/database-design/database-selection.md` | manual |
| ORM and query-builder selection | `skills/3. Data-AI/Database/database-design/orm-selection.md` | manual |
| Normalisation, keys, relationships, `ON DELETE` actions | `skills/3. Data-AI/Database/database-design/schema-design.md` | manual |
| Index selection and composite order | `skills/3. Data-AI/Database/database-design/indexing.md` | manual |
| Query optimisation patterns, N+1 fixes, monitoring queries | `skills/3. Data-AI/Database/sql-optimization-patterns/resources/implementation-playbook.md` | manual |
| Expand-contract SQL, batched backfills, rollback scripts | `skills/7. Security/Other/database-migrations-sql-migrations/resources/implementation-playbook.md` | manual |
| ORM migration examples (Sequelize, TypeORM, Prisma) and rollback styles | `skills/7. Security/Other/database-migration/SKILL.md` | manual |
| Cassandra and DynamoDB modelling checklist | `skills/5. General/Other/nosql-expert/SKILL.md` | manual |
| Postgres rule files: missing indexes, EXPLAIN, pooling, locking, RLS | `skills/3. Data-AI/Database/postgres-best-practices/rules` | manual |

All other skills assigned to this domain are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). All members are CC BY 4.0, so `NOTICE.md` holds only a pointer to these credits.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `database-architect` | `skills/3. Data-AI/Database/database-architect` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `database-design` | `skills/3. Data-AI/Database/database-design` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `postgresql` | `skills/3. Data-AI/Database/postgresql` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `database-optimizer` | `skills/3. Data-AI/Database/database-optimizer` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `sql-optimization-patterns` | `skills/3. Data-AI/Database/sql-optimization-patterns` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `database-migration` | `skills/7. Security/Other/database-migration` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `database-migrations-sql-migrations` | `skills/7. Security/Other/database-migrations-sql-migrations` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `nosql-expert` | `skills/5. General/Other/nosql-expert` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
