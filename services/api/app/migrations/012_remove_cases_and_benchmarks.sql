BEGIN IMMEDIATE;
DROP TABLE IF EXISTS case_attachment_intents;
DROP TABLE IF EXISTS case_creation_intents;
DROP TABLE IF EXISTS case_events;
DROP TABLE IF EXISTS case_notes;
DROP TABLE IF EXISTS case_evidence;
DROP TABLE IF EXISTS benchmark_predictions;
DROP TABLE IF EXISTS benchmark_runs;
DROP TABLE IF EXISTS dataset_evidence;
DROP TABLE IF EXISTS benchmark_datasets;
DROP INDEX IF EXISTS reports_by_case;
CREATE TABLE reports_without_cases (
 report_id TEXT PRIMARY KEY,
 analysis_id TEXT NOT NULL REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 version INTEGER NOT NULL,
 status TEXT NOT NULL,
 created_at REAL NOT NULL,
 finished_at REAL,
 snapshot_sha256 TEXT NOT NULL,
 snapshot BLOB NOT NULL,
 pdf BLOB,
 json_artifact BLOB,
 receipt BLOB,
 pdf_sha256 TEXT,
 json_sha256 TEXT,
 reason_code TEXT,
 idempotency_key TEXT,
 attempts INTEGER NOT NULL DEFAULT 0,
 lease_token TEXT,
 lease_until REAL,
 UNIQUE(analysis_id,version),
 UNIQUE(analysis_id,idempotency_key)
);
INSERT INTO reports_without_cases (
 report_id,analysis_id,version,status,created_at,finished_at,snapshot_sha256,snapshot,
 pdf,json_artifact,receipt,pdf_sha256,json_sha256,reason_code,idempotency_key,
 attempts,lease_token,lease_until
)
SELECT
 report_id,analysis_id,version,status,created_at,finished_at,snapshot_sha256,snapshot,
 pdf,json_artifact,receipt,pdf_sha256,json_sha256,reason_code,idempotency_key,
 attempts,lease_token,lease_until
FROM reports;
DROP TABLE reports;
ALTER TABLE reports_without_cases RENAME TO reports;
DROP TABLE IF EXISTS cases;
INSERT INTO schema_migrations(version) VALUES ('012_remove_cases_and_benchmarks.sql');
COMMIT;

