import hashlib
import os
from pathlib import Path

import pytest

from services.worker.forensics.stability import inspect_stability
from services.worker.forensics.technical import inspect_technical
from services.worker.inference.base import ModelInfo, ModelResult
from services.worker.pipeline import Worker
from services.worker.processes import ProcessFailure

from .conftest import authorization, image_bytes, upload


@pytest.mark.parametrize("format", ["JPEG", "PNG", "WEBP"])
def test_technical_observations_are_bounded_reproducible_and_not_origin_scores(tmp_path, format):
    path = tmp_path / "fixture"
    path.write_bytes(image_bytes(format, size=(401, 273)))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    result = inspect_technical(path)
    assert result == inspect_technical(path)
    assert result["sample_statistics"]["pixels"] <= 256 * 256
    assert result["format"] == format
    assert result["recipe"]["origin_threshold"] is None
    assert "ai_score" not in result
    assert bool(result["jpeg_quantization_tables"]) == (format == "JPEG")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest


def test_single_pixel_technical_image_handles_absent_neighbors(tmp_path):
    path = tmp_path / "tiny.png"
    path.write_bytes(image_bytes(size=(1, 1)))
    assert inspect_technical(path)["sample_statistics"]["mean_squared_adjacent_difference"] is None


class FixtureOnlyAdapter:
    """Deterministic adapter solely for testing diagnostic orchestration, never registered in production."""

    def describe(self):
        return ModelInfo("FIXTURE_ONLY", "0" * 64, "qa", "1" * 64, "higher_is_synthetic", "test")

    def predict(self, path):
        return ModelResult(-2.0, 0.119, 0.001, "fixture", "fixture")


def test_stability_preserves_original_and_counts_one_image(tmp_path):
    path = tmp_path / "original.png"
    path.write_bytes(image_bytes(size=(320, 250)))
    original = path.read_bytes()
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    baseline = {"raw_logit": -1.0, "sigmoid_score": 0.269}
    result = inspect_stability(path, FixtureOnlyAdapter(), scratch, baseline, lambda: None)
    assert path.read_bytes() == original
    assert not list(scratch.iterdir())
    assert result["unique_source_images"] == 1 and result["repeated_views"] == 4
    assert all(r["raw_logit_delta"] == -1 for r in result["rows"][1:])
    assert result["threshold_policy"] is None
    assert result["parent_sha256"] == hashlib.sha256(original).hexdigest()


def test_stability_cancellation_leaves_no_derivative(tmp_path):
    path = tmp_path / "original.png"
    path.write_bytes(image_bytes())

    def cancelled():
        raise ProcessFailure("CANCELLED")

    with pytest.raises(ProcessFailure, match="CANCELLED"):
        inspect_stability(
            path, FixtureOnlyAdapter(), tmp_path, {"raw_logit": 0, "sigmoid_score": 0.5}, cancelled
        )
    assert list(tmp_path.iterdir()) == [path]


def test_quick_vs_deep_and_idempotency_contract(app, client):
    receipt = upload(client).json()
    headers = {**authorization(receipt), "Idempotency-Key": "analysis-deep-qa"}
    request = {"evidence_id": receipt["evidence_id"], "mode": "deep"}
    response = client.post("/v1/analyses", json=request, headers=headers)
    assert response.status_code == 202, response.text
    assert "stability" in {s["name"] for s in response.json()["stages"]}
    assert client.post("/v1/analyses", json={**request, "mode": "quick"}, headers=headers).status_code == 409
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    worker.process_one()
    result = client.get(
        f"/v1/analyses/{response.json()['analysis_id']}", headers=authorization(receipt)
    ).json()
    assert next(s for s in result["stages"] if s["name"] == "stability")["status"] == "UNSUPPORTED"
    assert not any(f["claim_type"] == "PROCESSING_SENSITIVITY" for f in result["findings"])


@pytest.mark.skipif(
    os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1", reason="Requires qualified official CF-224 and CPU runtime"
)
def test_real_deep_worker_produces_persisted_same_image_responses(app, client, monkeypatch):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    source = Path(".data/models/commfor-224")
    target = app.state.settings.data_dir / "models/commfor-224"
    target.mkdir(parents=True)
    os.link(source / "model.safetensors", target / "model.safetensors")
    (target / "qualification.json").write_bytes((source / "qualification.json").read_bytes())
    receipt = upload(client, image_bytes("JPEG", size=(320, 256)), media="image/jpeg").json()
    response = client.post(
        "/v1/analyses",
        json={"evidence_id": receipt["evidence_id"], "mode": "deep"},
        headers=authorization(receipt),
    )
    assert response.status_code == 202
    assert Worker(app.state.settings, app.state.database, app.state.store).process_one()
    result = client.get(
        f"/v1/analyses/{response.json()['analysis_id']}", headers=authorization(receipt)
    ).json()
    finding = next(f for f in result["findings"] if f["claim_type"] == "PROCESSING_SENSITIVITY")
    assert finding["value"]["unique_source_images"] == 1
    assert len(finding["value"]["rows"]) == 4
    assert all(r["derived_sha256"] for r in finding["value"]["rows"])
    assert [r["status"] for r in finding["value"]["controlled_tests"]] == ["COMPLETED", "COMPLETED"]
    assert finding["value"]["model"]["weights_sha256"] != "0" * 64
