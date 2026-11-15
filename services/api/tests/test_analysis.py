import hashlib
import time

from services.worker.pipeline import Worker

from .conftest import authorization, upload


def start(client, receipt, key="analysis-retry-1"):
    response = client.post(
        "/v1/analyses",
        json={"evidence_id": receipt["evidence_id"]},
        headers={**authorization(receipt), "Idempotency-Key": key},
    )
    assert response.status_code == 202, response.text
    return response.json()


def worker(app):
    return Worker(app.state.settings, app.state.database, app.state.store)


def test_durable_partial_pipeline_and_export(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    assert run["status"] == "QUEUED"
    assert start(client, receipt)["analysis_id"] == run["analysis_id"]
    assert worker(app).process_one()
    assert not worker(app).process_one()
    path = f"/v1/analyses/{run['analysis_id']}"
    result = client.get(path, headers=authorization(receipt)).json()
    assert result["status"] == "PARTIAL"
    assert len(result["findings"]) >= 3
    assert next(s for s in result["stages"] if s["name"] == "c2pa")["status"] == "COMPLETED"
    assert (
        next(f for f in result["findings"] if f["method_id"] == "c2pa-reader")["value"]["presence"]
        == "ABSENT"
    )
    assert next(s for s in result["stages"] if s["name"] == "cf224")["status"] == "UNSUPPORTED"
    ids = {f["finding_id"] for f in result["findings"]}
    assert all(set(c["finding_ids"]) <= ids for c in result["assessment"]["claims"])

    def keys(value):
        if isinstance(value, dict):
            return set(value) | set().union(*(keys(v) for v in value.values()))
        if isinstance(value, list):
            return set().union(*(keys(v) for v in value))
        return set()

    assert not {"probability_fake", "probability_real", "authenticity_probability"} & keys(result)
    assert client.get(path, headers={"Authorization": "Bearer " + "b" * 43}).status_code == 404
    export = client.get(path + "/export", headers=authorization(receipt))
    assert export.headers["x-artifact-sha256"] == hashlib.sha256(export.content).hexdigest()
    second = start(client, receipt, "analysis-new-revision")
    assert second["analysis_id"] != run["analysis_id"]
    assert (
        client.delete(f"/v1/evidence/{receipt['evidence_id']}", headers=authorization(receipt)).status_code
        == 204
    )
    assert client.get(path + "/export", headers=authorization(receipt)).status_code == 404


def test_cancel_and_delete_queued_jobs(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    path = f"/v1/analyses/{run['analysis_id']}"
    assert client.get(path + "/export", headers=authorization(receipt)).status_code == 409
    result = client.post(path + "/cancel", headers=authorization(receipt)).json()
    assert result["status"] == "CANCELLED"
    assert all(s["status"] == "CANCELLED" for s in result["stages"])
    assert not worker(app).process_one()


def test_recovery_fences_old_worker_and_replays_without_duplicate_findings(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    first = worker(app)
    job = first.claim()
    with app.state.database.transaction() as db:
        db.execute("UPDATE jobs SET lease_until=?", (time.time() - 1,))
    second = worker(app)
    recovered = second.claim()
    assert recovered[0] == job[0] and recovered[1] != job[1]
    first.execute(*job)
    second.execute(*recovered)
    second.execute(*recovered)
    result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
    assert result["status"] == "PARTIAL"
    assert len(result["findings"]) == len({f["finding_id"] for f in result["findings"]})
    assert len(result["findings"]) >= 3


def test_corrupt_original_is_never_a_custody_success(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    app.state.store.original(receipt["sha256"]).write_bytes(b"tampered after upload")
    worker(app).process_one()
    result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
    stage = next(s for s in result["stages"] if s["name"] == "integrity")
    assert stage["status"] == "ERROR" and stage["reason_code"] == "CHECKSUM_MISMATCH"
    assert not any(f["claim_type"] == "BYTE_INTEGRITY" for f in result["findings"])


def test_dead_letter_after_bounded_worker_losses(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    for _ in range(app.state.settings.max_attempts):
        assert worker(app).claim()
        with app.state.database.transaction() as db:
            db.execute("UPDATE jobs SET lease_until=0")
    assert worker(app).claim() is None
    result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
    assert result["status"] == "FAILED"
    assert all(s["reason_code"] == "WORKER_RETRY_EXHAUSTED" for s in result["stages"])
