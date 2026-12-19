# services/api/app/migrations/

Sequential SQLite WAL schema migrations executed once in sorted filename order under `BEGIN IMMEDIATE` by `services/api/app/database.py`.

## Migration History

| File | Status | Purpose |
|---|---|---|
| `001_foundation.sql` | Active | `stored_objects`, `evidence`, `analyses`, `stages`, `findings`, `jobs`, `audit_events`, `worker_heartbeats` |
| `002_analysis_configs.sql` | Active | Frozen per-analysis configuration JSON (`analysis_configs`) |
| `003_reports.sql` | Active | Immutable versioned report snapshots and rendered artifacts (`reports`) |
| `004_private_cases.sql` | Historical | Created `owners`, `owner_keys`, `evidence.retention_until`, and retired case tables/`reports.case_id` |
| `005_benchmark_lab.sql` | Historical | Created retired benchmark tables (dropped by `012`) |
| `006_workspace_indexes.sql` | Historical | Created `owner_keys_by_owner` (active) and retired case/benchmark indexes |
| `007_workspace_recovery.sql` | Historical | Created retired `case_creation_intents` and `benchmark_runs_by_dataset` |
| `008_browser_sessions.sql` | Historical | Created retired `workspace_sessions` (dropped by `013`) |
| `009_temporary_workspaces.sql` | Historical | Created retired `temporary_workspaces` (dropped by `013`) |
| `010_temporary_evidence.sql` | Historical | Created retired `temporary_evidence` (dropped by `013`) |
| `011_case_attachment_intents.sql` | Historical | Created retired `case_attachment_intents` (dropped by `012`) |
| `012_remove_cases_and_benchmarks.sql` | Active | Drops all 10 retired case/benchmark tables, rebuilds `reports` without `case_id` (preserving existing report rows & blobs) |
| `013_remove_owners_and_sessions.sql` | Active | Drops all 5 retired owner/session tables (`temporary_evidence`, `temporary_workspaces`, `workspace_sessions`, `owner_keys`, `owners`) |

## Rules for New Migrations
- **Never edit or delete `001`–`013`** — existing SQLite databases track applied filenames in `schema_migrations`.
- Add `014_<name>.sql` ending with `INSERT INTO schema_migrations(version) VALUES ('014_<name>.sql');`.
- Do not put `;` inside SQL comments or string literals (`database.py` splits statements on `;`).
- Test upgrade against both a fresh DB and a populated DB with `PRAGMA foreign_key_check`.
