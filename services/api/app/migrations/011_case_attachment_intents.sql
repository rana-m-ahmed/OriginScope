BEGIN IMMEDIATE;
CREATE TABLE case_attachment_intents(
 case_id TEXT NOT NULL REFERENCES cases(case_id) ON DELETE CASCADE,
 idempotency_key TEXT NOT NULL,
 evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id) ON DELETE CASCADE,
 retain_days INTEGER NOT NULL,
 PRIMARY KEY(case_id,idempotency_key)
);
INSERT INTO schema_migrations(version) VALUES ('011_case_attachment_intents.sql');
COMMIT;
