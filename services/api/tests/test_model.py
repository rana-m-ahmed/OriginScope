import hashlib
import json
import os
from pathlib import Path

import pytest

from services.api.app.model_registry import MANIFEST, qualification
from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .test_analysis import start


def test_model_is_explicitly_unavailable_by_default(client):
    cards = client.get("/v1/models").json()
    assert cards[0]["model_id"] == "soko-786"
    assert "unchanged OwensLab commfor-224 checkpoint" in cards[0]["reason"]
    assert cards[0]["status"] == "BLOCKED_EXTERNAL_MODEL"
    assert cards[0]["score_direction"] is None
    assert cards[1]["model_id"] == "dinov3l-lora"
    assert cards[1]["status"] == "BLOCKED_EXTERNAL_MODEL"
    assert cards[1]["score_direction"] is None


def test_missing_or_changed_qualification_fails_closed(app, monkeypatch):
    from services.api.app.model_registry import dinov3_qualification

    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_DINOV3", "1")
    assert qualification(app.state.settings) is None
    assert dinov3_qualification(app.state.settings) is None
    folder = app.state.settings.data_dir / "models" / "commfor-224"
    folder.mkdir(parents=True)
    receipt = {"status": "PARITY_PASSED", "manifest_sha256": "wrong", "max_abs_logit_difference": 0}
    (folder / "qualification.json").write_text(json.dumps(receipt))
    assert qualification(app.state.settings) is None
    d_folder = app.state.settings.data_dir / "models" / "dinov3l-lora"
    d_folder.mkdir(parents=True)
    (d_folder / "qualification.json").write_text(json.dumps(receipt))
    assert dinov3_qualification(app.state.settings) is None


@pytest.mark.skipif(
    os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1",
    reason="Real ML is opt-in and requires qualified assets/runtime",
)
def test_real_worker_matches_qualified_checkpoint(app, client, monkeypatch):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    source = Path(".data/models/commfor-224")
    target = app.state.settings.data_dir / "models" / "commfor-224"
    target.mkdir(parents=True)
    os.link(source / "model.safetensors", target / "model.safetensors")
    (target / "qualification.json").write_bytes((source / "qualification.json").read_bytes())
    golden = json.loads((source / "qualification.json").read_text())["rows"][0]
    image = (source / "parity-fixtures" / golden["fixture"]).read_bytes()
    receipt = upload(client, image, media="image/jpeg").json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
    finding = next(f for f in result["findings"] if f["method_id"] == "commfor-224")
    assert abs(finding["value"]["raw_logit"] - golden["reference_raw_logit"]) <= 1e-5
    assert finding["value"]["score_direction"] == "higher_is_synthetic"
    assert finding["input_original_sha256"] == hashlib.sha256(image).hexdigest()
    assert finding["value"]["threshold_policy"] is None
    assert client.get("/v1/models").json()[0]["status"] == "QUALIFIED_LOCAL_ASSET"
    assert client.get("/health/ready").json()["model"] == "QUALIFIED_LOCAL_ASSET"
    pinned = json.loads(MANIFEST.read_text())
    assert finding["value"]["weights_sha256"] == pinned["weights_sha256"]


@pytest.mark.skipif(os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1", reason="Requires optional ML runtime")
def test_corrupt_model_hash_is_rejected(tmp_path):
    from services.worker.inference.cf224 import CF224

    weights = tmp_path / "bad.safetensors"
    weights.write_bytes(b"corrupt weights, never unpickle")
    with pytest.raises(ValueError, match="MODEL_CHECKSUM_MISMATCH"):
        CF224(weights)


@pytest.mark.skipif(os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1", reason="Requires qualified model runtime")
def test_extreme_aspect_input_is_typed_partial_without_native_allocation(app, client, monkeypatch):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    source = Path(".data/models/commfor-224")
    target = app.state.settings.data_dir / "models/commfor-224"
    target.mkdir(parents=True)
    os.link(source / "model.safetensors", target / "model.safetensors")
    (target / "qualification.json").write_bytes((source / "qualification.json").read_bytes())
    from .conftest import image_bytes

    receipt = upload(client, image_bytes(size=(16000, 1))).json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    try:
        assert worker.process_one()
        result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
        assert result["status"] == "PARTIAL"
        model = next(s for s in result["stages"] if s["name"] == "cf224")
        assert model["status"] == "ERROR" and model["reason_code"] == "MODEL_RESIZE_BUDGET_EXCEEDED"
        assert not any(f["claim_type"] == "MODEL_ORIGIN_SIGNAL" for f in result["findings"])
        assert result["assessment"]["verdict"]["code"] == "INCONCLUSIVE"
    finally:
        if worker.cf224:
            worker.cf224.close()
