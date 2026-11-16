BEGIN IMMEDIATE;
CREATE TABLE case_creation_intents(case_id TEXT PRIMARY KEY REFERENCES cases(case_id) ON DELETE CASCADE,payload_sha256 TEXT NOT NULL);
CREATE INDEX benchmark_runs_by_dataset ON benchmark_runs(dataset_id,created_at);
INSERT INTO schema_migrations(version) VALUES ('007_workspace_recovery.sql');
COMMIT;
