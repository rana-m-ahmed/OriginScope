"""SQLite WAL storage and job-queue boundary for single-node private deployments.

All SQL statements and transactions live behind this class so a future horizontal deployment
can swap in a PostgreSQL repository implementation without rewriting API routes or worker stages.
"""

import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS = Path(__file__).with_name("migrations")


class Database:
    def __init__(self, root: Path):
        root.mkdir(parents=True, exist_ok=True)
        self.path = root / "originscope.sqlite3"
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=NORMAL")
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version TEXT PRIMARY KEY)")
            for migration in sorted(MIGRATIONS.glob("*.sql")):
                if not db.execute(
                    "SELECT 1 FROM schema_migrations WHERE version=?", (migration.name,)
                ).fetchone():
                    # Run under one lock so simultaneous API/worker startup cannot race migrations.
                    for statement in migration.read_text(encoding="utf-8").split(";"):
                        statement = statement.strip()
                        if statement and statement not in ("BEGIN IMMEDIATE", "COMMIT"):
                            db.execute(statement)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA busy_timeout=30000")
        db.execute("PRAGMA temp_store=MEMORY")
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @contextmanager
    def transaction(self):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    def queue_counts(self) -> dict[str, int]:
        with self.connect() as db:
            return {
                "queued_analyses": db.execute("SELECT count(*) FROM jobs WHERE state='QUEUED'").fetchone()[0],
                "running_analyses": db.execute("SELECT count(*) FROM jobs WHERE state='RUNNING'").fetchone()[0],
                "queued_reports": db.execute("SELECT count(*) FROM reports WHERE status='QUEUED'").fetchone()[0],
                "running_reports": db.execute("SELECT count(*) FROM reports WHERE status='RUNNING'").fetchone()[0],
            }

    def prune_runtime_tables(
        self,
        *,
        heartbeat_ttl_seconds: float = 300,
        audit_max_rows: int = 5000,
    ) -> dict[str, int]:
        cutoff = time.time() - heartbeat_ttl_seconds
        with self.transaction() as db:
            heartbeats = db.execute(
                "DELETE FROM worker_heartbeats WHERE seen_at<?", (cutoff,)
            ).rowcount
            audit_rows = db.execute(
                "DELETE FROM audit_events WHERE id <= COALESCE("
                "(SELECT id FROM audit_events ORDER BY id DESC LIMIT 1 OFFSET ?), -1)",
                (audit_max_rows,),
            ).rowcount
        return {"heartbeats_pruned": heartbeats, "audit_events_pruned": audit_rows}
