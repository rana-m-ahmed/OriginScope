BEGIN IMMEDIATE;
CREATE TABLE temporary_workspaces (
 owner_id TEXT PRIMARY KEY REFERENCES owners(owner_id) ON DELETE CASCADE,
 expires_at REAL NOT NULL
);
CREATE INDEX temporary_workspaces_expiry ON temporary_workspaces(expires_at);
INSERT INTO schema_migrations(version) VALUES ('009_temporary_workspaces.sql');
COMMIT;
