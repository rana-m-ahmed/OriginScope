BEGIN IMMEDIATE;
CREATE TABLE benchmark_datasets(dataset_id TEXT PRIMARY KEY,owner_id TEXT NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,
 name TEXT NOT NULL,manifest_sha256 TEXT NOT NULL,manifest TEXT NOT NULL,preflight TEXT NOT NULL,created_at REAL NOT NULL,
 idempotency_key TEXT,UNIQUE(owner_id,idempotency_key));
CREATE TABLE dataset_evidence(dataset_id TEXT NOT NULL REFERENCES benchmark_datasets(dataset_id) ON DELETE CASCADE,
 evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id) ON DELETE CASCADE,retain_until REAL NOT NULL,
 PRIMARY KEY(dataset_id,evidence_id));
CREATE TABLE benchmark_runs(run_id TEXT PRIMARY KEY,dataset_id TEXT NOT NULL REFERENCES benchmark_datasets(dataset_id) ON DELETE CASCADE,
 owner_id TEXT NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,status TEXT NOT NULL,spec_sha256 TEXT NOT NULL,spec TEXT NOT NULL,
 created_at REAL NOT NULL,finished_at REAL,metrics TEXT,reason_code TEXT,cancel_requested INTEGER NOT NULL DEFAULT 0,
 attempts INTEGER NOT NULL DEFAULT 0,lease_token TEXT,lease_until REAL,idempotency_key TEXT,UNIQUE(owner_id,idempotency_key));
CREATE TABLE benchmark_predictions(run_id TEXT NOT NULL REFERENCES benchmark_runs(run_id) ON DELETE CASCADE,
 image_id TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(run_id,image_id));
INSERT INTO schema_migrations(version) VALUES ('005_benchmark_lab.sql');
COMMIT;
