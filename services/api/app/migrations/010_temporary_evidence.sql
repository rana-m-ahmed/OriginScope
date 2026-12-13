BEGIN IMMEDIATE;
CREATE TABLE temporary_evidence (
 owner_id TEXT NOT NULL REFERENCES owners(owner_id) ON DELETE CASCADE,
 evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id) ON DELETE CASCADE,
 PRIMARY KEY(owner_id,evidence_id)
);
CREATE INDEX temporary_evidence_by_evidence ON temporary_evidence(evidence_id);
INSERT INTO schema_migrations(version) VALUES ('010_temporary_evidence.sql');
COMMIT;
