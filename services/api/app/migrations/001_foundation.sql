BEGIN IMMEDIATE;
CREATE TABLE stored_objects (
 sha256 TEXT PRIMARY KEY, size INTEGER NOT NULL, ref_count INTEGER NOT NULL CHECK(ref_count >= 0)
);
CREATE TABLE evidence (
 evidence_id TEXT PRIMARY KEY, sha256 TEXT NOT NULL REFERENCES stored_objects(sha256),
 size INTEGER NOT NULL, media_type TEXT NOT NULL, width INTEGER NOT NULL, height INTEGER NOT NULL,
 preview_sha256 TEXT NOT NULL, token_hash TEXT NOT NULL, created_at REAL NOT NULL, expires_at REAL NOT NULL,
 upload_key TEXT, UNIQUE(token_hash, upload_key)
);
CREATE TABLE analyses (
 analysis_id TEXT PRIMARY KEY, evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id) ON DELETE CASCADE,
 original_sha256 TEXT NOT NULL, config_sha256 TEXT NOT NULL, created_at REAL NOT NULL,
 status TEXT NOT NULL, cancel_requested INTEGER NOT NULL DEFAULT 0,
 idempotency_key TEXT, UNIQUE(evidence_id,idempotency_key)
);
CREATE TABLE stages (
 analysis_id TEXT NOT NULL REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 name TEXT NOT NULL, status TEXT NOT NULL, reason_code TEXT, started_at REAL, finished_at REAL,
 PRIMARY KEY(analysis_id,name)
);
CREATE TABLE findings (
 finding_id TEXT PRIMARY KEY, analysis_id TEXT NOT NULL REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 stage_name TEXT NOT NULL, payload TEXT NOT NULL, UNIQUE(analysis_id,stage_name)
);
CREATE TABLE jobs (
 analysis_id TEXT PRIMARY KEY REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, lease_until REAL, lease_token TEXT
);
CREATE TABLE audit_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, object_id TEXT NOT NULL, action TEXT NOT NULL, at REAL NOT NULL
);
CREATE TABLE worker_heartbeats(worker_id TEXT PRIMARY KEY, seen_at REAL NOT NULL);
INSERT INTO schema_migrations(version) VALUES ('001_foundation.sql');
COMMIT;
