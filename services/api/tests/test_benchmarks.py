import copy
import hashlib
import json
import os
import time
from pathlib import Path

import pytest

from scripts.recompute_benchmark import recompute
from services.api.app.benchmark_preflight import preflight
from services.worker.benchmarks.metrics import calculate
from services.worker.pipeline import Worker

from .conftest import image_bytes, upload
from .test_cases import account


def manifest():
    return {
        "name": "Owned procedural QA",
        "task": "DEPLOYMENT_PERFORMANCE",
        "source_url": "local:procedural-fixtures",
        "license": "Self-created QA fixtures",
        "rights": "DECLARED_PRIVATE_USE_ALLOWED",
        "ancestry": "UNVERIFIED",
        "exposure": "DEVELOPMENT_EXPOSED",
        "retain_days": 1,
        "images": [
            {
                "image_id": str(i),
                "sha256": hashlib.sha256(str(i).encode()).hexdigest(),
                "format": "PNG",
                "source": "procedural",
                "parent_id": str(i),
                "label": i % 2,
                "role": "QA_FIXTURE",
            }
            for i in range(4)
        ],
    }


def attached(client):
    body = manifest()
    for i, row in enumerate(body["images"]):
        receipt = upload(client, content=image_bytes(size=(40 + i, 24)), token=str(i) * 43).json()
        row.update(
            sha256=receipt["sha256"], evidence_id=receipt["evidence_id"], access_token=receipt["access_token"]
        )
        row["label"] = None  # Procedural fixtures have no authentic/synthetic ground truth.
    return body


@pytest.mark.parametrize(
    "change,code",
    [
        (lambda m: m.update(rights="UNKNOWN"), "RIGHTS_NOT_ADMITTED"),
        (lambda m: m.update(license="unknown"), "LICENSE_UNKNOWN"),
        (lambda m: m["images"][0].update(role="FINAL_CONFIRMATION"), "ROLE_NOT_SUPPORTED"),
        (lambda m: m["images"][1].update(sha256=m["images"][0]["sha256"]), "CONFLICTING_DUPLICATE_LABELS"),
        (lambda m: m["images"][1].update(image_id="0"), "DUPLICATE_IMAGE_IDS"),
    ],
)
def test_preflight_blocks_invalid_admission(change, code):
    body = manifest()
    change(body)
    result = preflight(body)
    assert result.status == "BLOCKED"
    assert code in {i.code for i in result.issues}


def test_preflight_binary_confounds_and_parent_leakage():
    body = manifest()
    body["task"] = "FULL_SYNTHETIC_ORIGIN_BINARY"
    for row in body["images"]:
        row["format"] = "JPEG" if row["label"] else "PNG"
    assert "FORMAT_LABEL_CONFOUNDED" in {i.code for i in preflight(body).issues}
    body["images"][1].update(parent_id="0", source="different-source", role="DEVELOPMENT")
    assert "CROSS_ROLE_LEAKAGE" in {i.code for i in preflight(body).issues}
    clean = manifest()
    clean.update(
        task="FULL_SYNTHETIC_ORIGIN_BINARY", ancestry="DECLARED_REVIEWED", exposure="DECLARED_UNEXPOSED"
    )
    assert preflight(clean).status == "READY_DEVELOPMENT_ONLY"
    assert preflight(clean).independence == "UNVERIFIED"


def test_dataset_auth_identity_privacy_and_admission(app, client):
    _, _, headers = account(app)
    _, _, other = account(app, "Other")
    body = attached(client)
    route = "/v1/benchmarks/datasets"
    bad = copy.deepcopy(body)
    bad["images"][0]["sha256"] = "0" * 64
    assert client.post(route, json=bad, headers=headers).status_code == 409
    keyed = {**headers, "Idempotency-Key": "dataset-registration"}
    response = client.post(route, json=body, headers=keyed)
    assert response.status_code == 201, response.text
    dataset = response.json()
    assert client.post(route, json=body, headers=keyed).json() == dataset
    assert client.post(route, json={**body, "name": "Changed"}, headers=keyed).status_code == 409
    path = route + "/" + dataset["dataset_id"]
    assert client.get(path, headers=other).status_code == 404
    assert client.get(route, headers=other).json() == []
    with app.state.database.connect() as db:
        stored = db.execute("SELECT manifest FROM benchmark_datasets").fetchone()[0]
    for row in body["images"]:
        assert row["access_token"] not in stored
    assert "access_token" not in stored
    run = client.post("/v1/benchmarks/runs", json={"dataset_id": dataset["dataset_id"]}, headers=headers)
    assert run.status_code == 409 and run.json()["code"] == "MODEL_NOT_QUALIFIED"
    assert client.delete(path, headers=other).status_code == 404
    assert client.delete(path, headers=headers).status_code == 204


def test_manifest_only_and_blocked_datasets_cannot_execute(app, client):
    _, _, headers = account(app)
    for body, code in [
        (manifest(), "EVIDENCE_BYTES_UNAVAILABLE"),
        ({**manifest(), "rights": "RESTRICTED"}, "DATASET_NOT_ADMITTED"),
    ]:
        dataset = client.post("/v1/benchmarks/datasets", json=body, headers=headers).json()
        response = client.post(
            "/v1/benchmarks/runs", json={"dataset_id": dataset["dataset_id"]}, headers=headers
        )
        assert response.status_code == 409 and response.json()["code"] == code


def predictions(scores=(0.1, 0.7, 0.7, 0.9)):
    return [
        {**row, "status": "COMPLETED", "sigmoid_score": score, "raw_logit": 0.0, "latency_seconds": 0.01}
        for row, score in zip(manifest()["images"], scores, strict=True)
    ]


def test_metrics_ties_thresholds_intervals_and_failure_coverage():
    rows = predictions()
    result = calculate(rows, "FULL_SYNTHETIC_ORIGIN_BINARY", 0.7)
    # Independent pairwise definition of AUROC, including half credit for ties.
    expected = (
        sum(
            (p["sigmoid_score"] > n["sigmoid_score"]) + 0.5 * (p["sigmoid_score"] == n["sigmoid_score"])
            for p in rows
            if p["label"] == 1
            for n in rows
            if n["label"] == 0
        )
        / 4
    )
    assert result["auroc"] == expected == 0.875
    assert result["authentic_fpr"] == 0.5 and result["synthetic_recall"] == 1
    assert result["authentic_fpr_parent_bootstrap_95"] == [0, 1]
    assert result["sample_warning"] == "INSUFFICIENT_N"
    assert (
        calculate(predictions((0.1, 0.9, 0.2, 0.8)), "FULL_SYNTHETIC_ORIGIN_BINARY")["standardized_pauc_5pct"]
        == 1
    )
    assert calculate(predictions((0.5,) * 4), "FULL_SYNTHETIC_ORIGIN_BINARY")["standardized_pauc_5pct"] == 0.5
    assert "authentic_fpr" not in calculate(rows, "FULL_SYNTHETIC_ORIGIN_BINARY")
    rows[0] = {**rows[0], "status": "ERROR", "reason_code": "INPUT_UNAVAILABLE"}
    result = calculate(rows, "DEPLOYMENT_PERFORMANCE")
    assert result["error_images"] == 1 and result["completed_images"] == 3
    assert "auroc" not in result
    assert calculate(rows[1:2], "FULL_SYNTHETIC_ORIGIN_BINARY")["auroc"] is None


@pytest.mark.parametrize(
    "field,value", [("sigmoid_score", float("nan")), ("raw_logit", float("inf")), ("latency_seconds", -1)]
)
def test_metrics_reject_nonfinite_or_invalid_outputs(field, value):
    rows = predictions()
    rows[0][field] = value
    with pytest.raises(ValueError):
        calculate(rows, "DEPLOYMENT_PERFORMANCE")
    with pytest.raises(ValueError):
        calculate(predictions() * 2, "FULL_SYNTHETIC_ORIGIN_BINARY")


@pytest.mark.skipif(os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1", reason="Requires qualified local CPU model")
def test_real_benchmark_replay_recovery_cancel_and_integrity(app, client, monkeypatch, tmp_path):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    source = Path(".data/models/commfor-224")
    target = app.state.settings.data_dir / "models/commfor-224"
    target.mkdir(parents=True)
    os.link(source / "model.safetensors", target / "model.safetensors")
    (target / "qualification.json").write_bytes((source / "qualification.json").read_bytes())
    _, _, headers = account(app)
    _, _, other = account(app, "Other")
    body = attached(client)
    dataset = client.post("/v1/benchmarks/datasets", json=body, headers=headers).json()
    request = {"dataset_id": dataset["dataset_id"]}
    keyed = {**headers, "Idempotency-Key": "benchmark-run-key"}
    queued = client.post("/v1/benchmarks/runs", json=request, headers=keyed)
    assert queued.status_code == 202, queued.text
    history_path = "/v1/benchmarks/datasets/" + dataset["dataset_id"] + "/runs"
    assert client.get(history_path, headers=headers).json()[0]["run_id"] == queued.json()["run_id"]
    assert client.get(history_path, headers=other).status_code == 404
    run_id = queued.json()["run_id"]
    path = "/v1/benchmarks/runs/" + run_id
    assert client.post("/v1/benchmarks/runs", json=request, headers=keyed).json()["run_id"] == run_id
    assert (
        client.post("/v1/benchmarks/runs", json={**request, "threshold": 0.5}, headers=keyed).status_code
        == 409
    )
    assert client.get(path, headers=other).status_code == 404
    assert client.get(path + "/export", headers=headers).status_code == 409
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    result = client.get(path, headers=headers).json()
    assert result["status"] == "COMPLETED", result
    assert len(result["predictions"]) == 4
    assert result["metrics"]["classification_metrics"] == "NOT_APPLICABLE_TO_DEPLOYMENT_PERFORMANCE"
    exported = client.get(path + "/export", headers=headers)
    assert hashlib.sha256(exported.content).hexdigest() == exported.headers["X-Artifact-SHA256"]
    saved = tmp_path / "benchmark.json"
    saved.write_bytes(exported.content)
    assert recompute(saved)["status"] == "RECOMPUTED"
    # An expired, exhausted job terminates rather than being reclaimed forever.
    exhausted = client.post("/v1/benchmarks/runs", json=request, headers=headers).json()
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE benchmark_runs SET status='RUNNING',lease_until=?,attempts=3 WHERE run_id=?",
            (time.time() - 1, exhausted["run_id"]),
        )
    assert not worker.process_one()
    dead = client.get("/v1/benchmarks/runs/" + exhausted["run_id"], headers=headers).json()
    assert dead["status"] == "FAILED" and dead["finished_at"] is not None
    assert dead["reason_code"] == "BENCHMARK_RETRY_EXHAUSTED"
    corrupt = exported.json()
    corrupt["run"]["predictions"][0]["label"] = 1
    saved.write_text(json.dumps(corrupt))
    with pytest.raises(ValueError, match="identity or label"):
        recompute(saved)
    # Simulate restart after all rows committed: resume must reuse them without inference.
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE benchmark_runs SET status='RUNNING',lease_until=?,attempts=1 WHERE run_id=?",
            (time.time() - 1, run_id),
        )
    assert worker.process_one()
    assert client.get(path, headers=headers).json()["predictions"] == result["predictions"]
    cancelled = client.post("/v1/benchmarks/runs", json=request, headers=headers).json()
    cp = "/v1/benchmarks/runs/" + cancelled["run_id"]
    assert client.post(cp + "/cancel", headers=headers).json()["status"] == "CANCELLED"
    assert not worker.process_one()
    broken = client.post("/v1/benchmarks/runs", json=request, headers=headers).json()
    with app.state.database.transaction() as db:
        db.execute("UPDATE benchmark_runs SET spec_sha256=? WHERE run_id=?", ("0" * 64, broken["run_id"]))
    assert worker.process_one()
    failed = client.get("/v1/benchmarks/runs/" + broken["run_id"], headers=headers).json()
    assert failed["reason_code"] == "FROZEN_SPEC_OR_CODE_MISMATCH" and not failed["predictions"]
    # Running cancellation is observed between real inference rows.
    cancel_running = client.post("/v1/benchmarks/runs", json=request, headers=headers).json()
    running_path = "/v1/benchmarks/runs/" + cancel_running["run_id"]
    native_predict = worker.cf224.predict

    def predict_and_cancel(path):
        actual = native_predict(path)
        assert client.post(running_path + "/cancel", headers=headers).status_code == 200
        return actual

    monkeypatch.setattr(worker.cf224, "predict", predict_and_cancel)
    assert worker.process_one()
    stopped = client.get(running_path, headers=headers).json()
    assert stopped["status"] == "CANCELLED" and len(stopped["predictions"]) == 1
    monkeypatch.setattr(worker.cf224, "predict", native_predict)
    # A missing original yields an error row, never a fabricated score or silently smaller denominator.
    partial = client.post("/v1/benchmarks/runs", json=request, headers=headers).json()
    app.state.store.original(body["images"][0]["sha256"]).unlink()
    assert worker.process_one()
    partial_path = "/v1/benchmarks/runs/" + partial["run_id"]
    partial_result = client.get(partial_path, headers=headers).json()
    assert partial_result["status"] == "PARTIAL"
    assert partial_result["metrics"]["error_images"] == 1
    error_row = next(p for p in partial_result["predictions"] if p["status"] == "ERROR")
    assert error_row["sigmoid_score"] is None
    saved.write_bytes(client.get(partial_path + "/export", headers=headers).content)
    assert recompute(saved)["status"] == "RECOMPUTED"
    assert (
        client.delete("/v1/benchmarks/datasets/" + dataset["dataset_id"], headers=headers).status_code == 204
    )
    assert client.get(path, headers=headers).status_code == 404
