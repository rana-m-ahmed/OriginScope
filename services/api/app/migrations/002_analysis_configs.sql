BEGIN IMMEDIATE;
CREATE TABLE analysis_configs (
 analysis_id TEXT PRIMARY KEY REFERENCES analyses(analysis_id) ON DELETE CASCADE,
 payload TEXT NOT NULL
);
INSERT INTO schema_migrations(version) VALUES ('002_analysis_configs.sql');
COMMIT;
