BEGIN IMMEDIATE;
CREATE TABLE owners(owner_id TEXT PRIMARY KEY,label TEXT NOT NULL,created_at REAL NOT NULL);
CREATE TABLE owner_keys(token_hash TEXT PRIMARY KEY,owner_id TEXT NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,
 created_at REAL NOT NULL,expires_at REAL NOT NULL,revoked INTEGER NOT NULL DEFAULT 0);
CREATE TABLE cases(case_id TEXT PRIMARY KEY,owner_id TEXT NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,
 title TEXT NOT NULL,description TEXT NOT NULL,version INTEGER NOT NULL DEFAULT 1,created_at REAL NOT NULL,updated_at REAL NOT NULL,
 idempotency_key TEXT,UNIQUE(owner_id,idempotency_key));
CREATE TABLE case_evidence(case_id TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
 evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id) ON DELETE CASCADE,retain_until REAL NOT NULL,attached_at REAL NOT NULL,
 PRIMARY KEY(case_id,evidence_id));
CREATE TABLE case_notes(note_id TEXT NOT NULL,revision INTEGER NOT NULL,case_id TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
 text TEXT NOT NULL,evidence_id TEXT REFERENCES evidence(evidence_id) ON DELETE CASCADE,created_at REAL NOT NULL,
 idempotency_key TEXT,PRIMARY KEY(note_id,revision),UNIQUE(case_id,idempotency_key));
CREATE TABLE case_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,case_id TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
 action TEXT NOT NULL,object_id TEXT,at REAL NOT NULL);
ALTER TABLE evidence ADD COLUMN retention_until REAL;
UPDATE evidence SET retention_until=expires_at;
ALTER TABLE reports ADD COLUMN case_id TEXT REFERENCES cases(case_id) ON DELETE CASCADE;
INSERT INTO schema_migrations(version) VALUES ('004_private_cases.sql');
COMMIT;
