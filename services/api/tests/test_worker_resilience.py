"""Worker resilience, database housekeeping, qualification cache, and health endpoint tests."""

import hashlib
import json
import time

from services.api.app.model_registry import clear_qualification_cache, qualification
from services.worker.pipeline import RECONCILE_INTERVAL_SECONDS, Worker


def test_prune_runtime_tables_removes_stale_heartbeats_and_caps_audit_events(app):
    db = app.state.database
    now = time.time()
    with db.transaction() as conn:
        conn.execute("INSERT INTO worker_heartbeats VALUES ('stale-1', ?)", (now - 600,))
        conn.execute("INSERT INTO worker_heartbeats VALUES ('fresh-1', ?)", (now,))
        for i in range(15):
            conn.execute("INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)", (f"o{i}", "TEST", now + i))

    stats = db.prune_runtime_tables(heartbeat_ttl_seconds=300, audit_max_rows=5)
    assert stats["heartbeats_pruned"] == 1
    assert stats["audit_events_pruned"] == 10
    with db.connect() as conn:
        assert [r[0] for r in conn.execute("SELECT worker_id FROM worker_heartbeats")] == ["fresh-1"]
        assert conn.execute("SELECT count(*) FROM audit_events").fetchone()[0] == 5


def test_worker_throttles_reconcile_on_idle_polls(app, monkeypatch):
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    calls = []
    monkeypatch.setattr(app.state.store, "reconcile", lambda: calls.append(time.monotonic()))

    assert not worker.process_one()
    assert not worker.process_one()
    assert len(calls) == 1

    # Forcing reconcile runs immediately; advancing past interval triggers again.
    assert not worker.process_one(force_reconcile=True)
    assert len(calls) == 2

    worker._last_reconcile -= RECONCILE_INTERVAL_SECONDS + 1
    assert not worker.process_one()
    assert len(calls) == 3


def test_health_ready_reports_per_check_status_and_queue_counts(app, client):
    with app.state.database.transaction() as conn:
        conn.execute("INSERT OR REPLACE INTO worker_heartbeats VALUES ('w1', ?)", (time.time(),))

    response = client.get("/health/ready")
    assert response.status_code == 200
    body = response.json()
    assert body["worker"] == "LIVE"
    assert body["storage"] == "SQLITE_READY"
    assert body["checks"]["cf-224"] == "NOT_QUALIFIED"
    assert body["checks"]["fvt-639"] == "NOT_QUALIFIED"
    assert body["queue"] == {
        "queued_analyses": 0,
        "running_analyses": 0,
        "queued_reports": 0,
        "running_reports": 0,
    }


def test_qualification_cache_invalidates_when_receipt_changes(app, monkeypatch):
    from services.api.app import model_registry

    clear_qualification_cache()
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    model_dir = app.state.settings.data_dir / "models" / "commfor-224"
    model_dir.mkdir(parents=True)
    (model_dir / "model.safetensors").write_bytes(b"placeholder")
    receipt = model_dir / "qualification.json"
    manifest_sha = hashlib.sha256(model_registry.MANIFEST.read_bytes()).hexdigest()
    receipt.write_text(
        json.dumps({"status": "PARITY_PASSED", "manifest_sha256": manifest_sha, "max_abs_logit_difference": 0.0}),
        encoding="utf-8",
    )
    assert qualification(app.state.settings) is not None
    # Cached hit returns same object identity without re-hashing
    first = qualification(app.state.settings)
    second = qualification(app.state.settings)
    assert first is second

    # Mutate receipt to FAIL with different size -> cache invalidates immediately
    receipt.write_text(
        json.dumps({"status": "FAILED", "manifest_sha256": manifest_sha, "max_abs_logit_difference": 1.0, "x": "changed"}),
        encoding="utf-8",
    )
    assert qualification(app.state.settings) is None
    clear_qualification_cache()
