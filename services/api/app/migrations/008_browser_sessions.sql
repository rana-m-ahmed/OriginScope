CREATE TABLE IF NOT EXISTS workspace_sessions (
    session_hash TEXT PRIMARY KEY,
    owner_key_hash TEXT NOT NULL REFERENCES owner_keys(token_hash) ON DELETE CASCADE,
    csrf_token TEXT NOT NULL,
    created_at REAL NOT NULL,
    expires_at REAL NOT NULL,
    last_seen REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS workspace_sessions_expiry ON workspace_sessions(expires_at);
INSERT INTO schema_migrations(version) VALUES ('008_browser_sessions.sql');
