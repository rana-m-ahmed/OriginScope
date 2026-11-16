"""Kill a real job claimant, then complete that same leased intent with qualified CF-224."""

import hashlib
import json
import multiprocessing
import os
import time
from pathlib import Path

from fastapi.testclient import TestClient

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.evidence import EvidenceStore
from services.api.app.main import create_app
from services.worker.pipeline import Worker

ROOT = Path(".data/rigorous-campaign-20261116")


def claim_and_pause(root, ready):
    settings = Settings(data_dir=Path(root), lease_seconds=1)
    database = Database(settings.data_dir)
    worker = Worker(settings, database, EvidenceStore(settings, database))
    assert worker.claim()
    ready.set()
    time.sleep(60)


def run():
    os.environ["ORIGINSCOPE_ENABLE_CF224"] = "1"
    lab = (ROOT / "recovery-lab-default-replacement").resolve()
    models = lab / "models" / "commfor-224"
    models.mkdir(parents=True, exist_ok=True)
    original_models = Path(".data/models/commfor-224")
    weights = models / "model.safetensors"
    if not weights.exists():
        os.link(original_models / "model.safetensors", weights)
    (models / "qualification.json").write_bytes((original_models / "qualification.json").read_bytes())
    settings = Settings(data_dir=lab)
    app = create_app(settings)
    checks = []
    context = multiprocessing.get_context("spawn")
    ready = context.Event()
    child = context.Process(target=claim_and_pause, args=(str(lab), ready))
    replacement = None
    try:
        with TestClient(app) as client:
            original = (ROOT / "sources/camera-astronaut.png").read_bytes()
            response = client.post(
                "/v1/evidence",
                content=original,
                headers={"Authorization": "Bearer " + "r" * 43, "Content-Type": "image/png"},
            )
            response.raise_for_status()
            receipt = response.json()
            headers = {"Authorization": "Bearer " + receipt["access_token"]}
            response = client.post(
                "/v1/analyses", json={"evidence_id": receipt["evidence_id"]}, headers=headers
            )
            response.raise_for_status()
            identifier = response.json()["analysis_id"]
            child.start()
            assert ready.wait(20), "Isolated claimant did not become ready"
            child.kill()
            child.join(10)
            checks.append({"name": "real_claimant_killed", "passed": not child.is_alive()})
            time.sleep(1.2)
            replacement = Worker(settings, app.state.database, app.state.store)
            assert replacement.process_one()
            result = client.get("/v1/analyses/" + identifier, headers=headers).json()
            model = next(f["value"] for f in result["findings"] if f["claim_type"] == "MODEL_ORIGIN_SIGNAL")
            with app.state.database.connect() as db:
                attempts = db.execute(
                    "SELECT attempts FROM jobs WHERE analysis_id=?", (identifier,)
                ).fetchone()[0]
            checks.extend(
                [
                    {
                        "name": "replacement_completed_real_model",
                        "passed": result["status"] == "COMPLETED",
                        "logit": model["raw_logit"],
                    },
                    {"name": "lease_reclaimed_once", "passed": attempts == 2, "attempts": attempts},
                    {
                        "name": "unique_findings",
                        "passed": len(result["findings"])
                        == len({f["finding_id"] for f in result["findings"]}),
                    },
                    {
                        "name": "original_unchanged",
                        "passed": hashlib.sha256(
                            client.get(
                                "/v1/evidence/" + receipt["evidence_id"] + "/content", headers=headers
                            ).content
                        ).hexdigest()
                        == hashlib.sha256(original).hexdigest(),
                    },
                ]
            )
            checks.append(
                {
                    "name": "isolated_evidence_deleted",
                    "passed": client.delete(
                        "/v1/evidence/" + receipt["evidence_id"], headers=headers
                    ).status_code
                    == 204,
                }
            )
    finally:
        if child.is_alive():
            child.kill()
            child.join(10)
        if replacement and replacement.cf224:
            replacement.cf224.close()
    output = {
        "scope": "Actual OS-killed claimant; isolated local API transport and database; claimant lease shortened to one second, replacement uses production-default 120 seconds and real pinned model. Not a power-loss or distributed failover certification.",
        "harness_correction": "Initial replacement also used a one-second lease, which correctly fenced its slow model startup and left CF RUNNING. Corrected replacement to default 120 seconds; this was a test configuration error, not a successful model recovery.",
        "checks": checks,
    }
    (ROOT / "recovery-results.json").write_text(json.dumps(output, indent=2))
    print(json.dumps(output), flush=True)
    assert all(c["passed"] for c in checks)


if __name__ == "__main__":
    run()
