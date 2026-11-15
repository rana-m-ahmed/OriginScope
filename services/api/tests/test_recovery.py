"""An actual killed child worker, in addition to deterministic lease fencing unit scenarios."""

import multiprocessing
import time
from dataclasses import replace
from pathlib import Path

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.evidence import EvidenceStore
from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .test_analysis import start


def claim_and_pause(root, ready):
    settings = Settings(data_dir=Path(root), lease_seconds=1)
    database = Database(settings.data_dir)
    worker = Worker(settings, database, EvidenceStore(settings, database))
    assert worker.claim()
    ready.set()
    time.sleep(60)


def test_killed_worker_is_reclaimed_by_replacement(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    child = context.Process(target=claim_and_pause, args=(str(app.state.settings.data_dir), ready))
    child.start()
    try:
        assert ready.wait(timeout=15), "child did not claim the durable job"
        child.kill()
        child.join(timeout=5)
        assert not child.is_alive()
        time.sleep(1.1)
        replacement = Worker(
            replace(app.state.settings, lease_seconds=2), app.state.database, app.state.store
        )
        assert replacement.process_one()
        response = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt))
        assert response.json()["status"] == "PARTIAL"
        assert len(response.json()["findings"]) == 2
    finally:
        if child.is_alive():
            child.kill()
            child.join(timeout=5)
