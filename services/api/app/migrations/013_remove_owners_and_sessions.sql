BEGIN IMMEDIATE;
DROP TABLE IF EXISTS temporary_evidence;
DROP TABLE IF EXISTS temporary_workspaces;
DROP TABLE IF EXISTS workspace_sessions;
DROP TABLE IF EXISTS owner_keys;
DROP TABLE IF EXISTS owners;
INSERT INTO schema_migrations(version) VALUES ('013_remove_owners_and_sessions.sql');
COMMIT;
