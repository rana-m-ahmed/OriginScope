BEGIN IMMEDIATE;
CREATE TABLE reports (
 report_id TEXT PRIMARY KEY, analysis_id TEXT NOT NULL REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 version INTEGER NOT NULL, status TEXT NOT NULL, created_at REAL NOT NULL, finished_at REAL,
 snapshot_sha256 TEXT NOT NULL, snapshot BLOB NOT NULL, pdf BLOB, json_artifact BLOB, receipt BLOB,
 pdf_sha256 TEXT, json_sha256 TEXT, reason_code TEXT,
 idempotency_key TEXT, attempts INTEGER NOT NULL DEFAULT 0, lease_token TEXT, lease_until REAL,
 UNIQUE(analysis_id,version), UNIQUE(analysis_id,idempotency_key)
);
INSERT INTO schema_migrations(version) VALUES ('003_reports.sql');
COMMIT;
