"""Numeric, resource and measurement oracles. Fixtures do not claim detector accuracy."""

import hashlib
import json
import math
import os
from dataclasses import asdict

import pytest
from PIL import Image

from services.api.app.model_registry import MANIFEST, qualification
from services.worker.forensics.multiscale import inspect_multiscale, model_coverage
from services.worker.forensics.technical import inspect_technical
from services.worker.inference.base import ModelInfo
from services.worker.inference.input_policy import validate_input
from services.worker.processes import ProcessFailure


@pytest.mark.parametrize(
    "difference", [float("nan"), float("inf"), -1.0, True, None, "0", [], {}, 0.0001, 10**400]
)
def test_qualification_rejects_invalid_parity_measurements(app, monkeypatch, difference):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    folder = app.state.settings.data_dir / "models/commfor-224"
    folder.mkdir(parents=True)
    (folder / "model.safetensors").write_bytes(b"not executed")
    receipt = {
        "manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
        "status": "PARITY_PASSED",
        "max_abs_logit_difference": difference,
    }
    (folder / "qualification.json").write_text(json.dumps(receipt))
    assert qualification(app.state.settings) is None


@pytest.mark.parametrize("body", [[], None, True, 3])
def test_wrong_qualification_shape_fails_closed(app, monkeypatch, body):
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    folder = app.state.settings.data_dir / "models/commfor-224"
    folder.mkdir(parents=True)
    (folder / "qualification.json").write_text(json.dumps(body))
    assert qualification(app.state.settings) is None


def adapter_with_response(monkeypatch, response, *, identity=None):
    from services.worker.inference import isolated

    pinned = json.loads(MANIFEST.read_bytes())
    metadata = {field: pinned[field] for field in ModelInfo.__dataclass_fields__}
    if identity is not None:
        metadata = identity

    class Channel:
        closed = False

        def __init__(self, *args, **kwargs):
            self.metadata = metadata

        def request(self, body):
            return response

        def close(self):
            self.closed = True

    from services.worker.inference import isolated_base

    monkeypatch.setattr(isolated_base, "ResidentChannel", Channel)
    monkeypatch.setattr(isolated, "validate_input", lambda path: None)
    return isolated, Channel


@pytest.mark.parametrize(
    "patch",
    [
        {"raw_logit": True},
        {"sigmoid_score": False},
        {"latency_seconds": True},
        {"raw_logit": float("nan")},
        {"sigmoid_score": float("inf")},
        {"raw_logit": 0, "sigmoid_score": 0.9},
        {"raw_logit": "0"},
        {"raw_logit": 10**400},
        {"latency_seconds": -1},
        {"sigmoid_score": 1.01},
        {"device": "cuda"},
    ],
)
def test_inconsistent_or_invalid_predictions_close_channel(monkeypatch, tmp_path, patch):
    response = {
        "raw_logit": 0.0,
        "sigmoid_score": 0.5,
        "latency_seconds": 0.01,
        "device": "cpu",
        "precision": "float32",
        **patch,
    }
    isolated, _ = adapter_with_response(monkeypatch, response)
    adapter = isolated.IsolatedCF224(tmp_path / "model.safetensors")
    with pytest.raises(ProcessFailure, match="MODEL_INVALID_OUTPUT"):
        adapter.predict(tmp_path / "unused.png")
    assert adapter.channel.closed


@pytest.mark.parametrize("logit,score", [(-1000, 0), (1000, 1), (0, 0.5), (-2, 0.119202919)])
def test_valid_float32_scores_and_saturated_tails_are_accepted(monkeypatch, tmp_path, logit, score):
    response = {
        "raw_logit": logit,
        "sigmoid_score": score,
        "latency_seconds": 0.01,
        "device": "cpu",
        "precision": "float32",
    }
    isolated, _ = adapter_with_response(monkeypatch, response)
    adapter = isolated.IsolatedCF224(tmp_path / "model.safetensors")
    assert asdict(adapter.predict(tmp_path / "unused.png")) == response
    assert not adapter.channel.closed


def test_model_identity_mismatch_closes_started_child(monkeypatch, tmp_path):
    isolated, channel = adapter_with_response(monkeypatch, {}, identity={})
    closed = []
    monkeypatch.setattr(channel, "close", lambda self: closed.append(True))
    with pytest.raises(ProcessFailure, match="MODEL_IDENTITY_MISMATCH"):
        isolated.IsolatedCF224(tmp_path / "model.safetensors")
    assert closed == [True]


def test_restarted_runtime_identity_is_rechecked(monkeypatch, tmp_path):
    isolated, channel = adapter_with_response(monkeypatch, {})
    adapter = isolated.IsolatedCF224(tmp_path / "model.safetensors")

    def restarted(self, body):
        self.metadata = {**self.metadata, "score_direction": "higher_is_authentic"}
        return {}

    monkeypatch.setattr(channel, "request", restarted)
    with pytest.raises(ProcessFailure, match="MODEL_IDENTITY_MISMATCH"):
        adapter.predict(tmp_path / "unused.png")
    assert adapter.channel.closed


@pytest.mark.parametrize("size", [(16000, 1), (1, 16000)])
def test_thin_images_are_rejected_before_native_resize(tmp_path, size):
    path = tmp_path / "thin.png"
    Image.new("RGB", size).save(path)
    assert path.stat().st_size < 100000
    with pytest.raises(ProcessFailure, match="MODEL_RESIZE_BUDGET_EXCEEDED"):
        validate_input(path)


def test_reasonable_panorama_remains_supported(tmp_path):
    path = tmp_path / "panorama.png"
    Image.new("RGB", (3000, 300)).save(path)
    validate_input(path)


def test_native_haar_zero_variance_is_undefined_not_clean():
    result = inspect_multiscale(Image.new("RGB", (32, 32), (200, 200, 200)))
    assert result["input_centered_energy"] == 0
    assert result["detail_energy_fraction"] is None
    assert result["fraction_status"] == "ZERO_INPUT_VARIANCE"


@pytest.mark.parametrize("direction,band", [("x", "x_detail"), ("y", "y_detail"), ("xy", "diagonal")])
def test_haar_stripes_have_known_directional_energy(direction, band):
    image = Image.new("L", (32, 32))
    image.putdata(
        [
            255 * ((x % 2) if direction == "x" else (y % 2) if direction == "y" else (x + y) % 2)
            for y in range(32)
            for x in range(32)
        ]
    )
    result = inspect_multiscale(image)
    assert result["levels"][0]["energy_fraction"][band] == pytest.approx(1)
    assert result["detail_energy_fraction"] == pytest.approx(1)
    assert result["remaining_lowpass_energy"] == pytest.approx(0)


def test_haar_energy_conservation_and_brightness_invariance():
    image = Image.new("L", (39, 43))
    pixels = [(x * 7 + y * 13) % 120 for y in range(43) for x in range(39)]
    image.putdata(pixels)
    shifted = Image.new("L", image.size)
    shifted.putdata([p + 100 for p in pixels])
    result = inspect_multiscale(image)
    assert result["levels"] == inspect_multiscale(shifted)["levels"]
    energy = sum(
        sum(level["mean_square"].values()) * level["coefficients_per_band"] for level in result["levels"]
    )
    assert energy + result["remaining_lowpass_energy"] == pytest.approx(result["input_centered_energy"])
    assert result["region"]["width"] % 8 == result["region"]["height"] % 8 == 0
    assert json.loads(json.dumps(result, allow_nan=False)) == result


def test_coverage_exposes_center_crop_blind_area():
    result = model_coverage(1600, 400)
    assert result["resized_size"] == [1024, 256]
    assert result["encoded_region"] == {"x": 625, "y": 25, "width": 350, "height": 350}
    assert result["geometric_area_fraction"] == pytest.approx(350 * 350 / (1600 * 400))
    assert not result["short_edge_upscaled"]
    assert model_coverage(64, 64)["short_edge_upscaled"]


def test_new_recipe_extends_context_without_rewriting_legacy_findings(tmp_path):
    path = tmp_path / "image.png"
    Image.new("RGB", (321, 273), (120, 100, 140)).save(path)
    old = inspect_technical(path, "bounded-raster-v2")
    new = inspect_technical(path)
    assert old["spatial_diagnostics"] == new["spatial_diagnostics"]
    assert old["sample_statistics"] == new["sample_statistics"]
    assert "multiscale_diagnostics" not in old
    assert new["recipe"]["id"] == "bounded-raster-v3"
    assert math.isfinite(new["model_input_geometry"]["geometric_area_fraction"])


@pytest.mark.parametrize("size", [(1, 1), (7, 100), (100, 7)])
def test_haar_tiny_regions_never_invent_measurements(size):
    result = inspect_multiscale(Image.new("RGB", size))
    assert result["status"] == "INSUFFICIENT_REGION"
    assert result["levels"] == [] and result["detail_energy_fraction"] is None


def test_stability_enforces_deadline_after_last_native_call(tmp_path, monkeypatch):
    from services.worker.forensics import stability

    from .test_diagnostics import FixtureOnlyAdapter

    path = tmp_path / "original.png"
    Image.new("RGB", (32, 32)).save(path)
    clock = [0]
    monkeypatch.setattr(stability.time, "perf_counter", lambda: clock[0])

    class DeadlineAdapter(FixtureOnlyAdapter):
        def predict(self, derived):
            clock[0] = 46
            return super().predict(derived)

    with pytest.raises(ProcessFailure, match="DEEP_TIME_BUDGET_EXCEEDED"):
        stability.inspect_stability(
            path, DeadlineAdapter(), tmp_path, {"raw_logit": 0, "sigmoid_score": 0.5}, lambda: None
        )
    assert list(tmp_path.iterdir()) == [path]


def test_stability_checks_cancellation_after_native_return(tmp_path):
    from services.worker.forensics.stability import inspect_stability

    from .test_diagnostics import FixtureOnlyAdapter

    path = tmp_path / "original.png"
    Image.new("RGB", (32, 32)).save(path)
    predicted = []

    class CancellingAdapter(FixtureOnlyAdapter):
        def predict(self, derived):
            predicted.append(derived)
            return super().predict(derived)

    def cancel_after_inference():
        if predicted:
            raise ProcessFailure("CANCELLED")

    with pytest.raises(ProcessFailure, match="CANCELLED"):
        inspect_stability(
            path,
            CancellingAdapter(),
            tmp_path,
            {"raw_logit": 0, "sigmoid_score": 0.5},
            cancel_after_inference,
        )
    assert list(tmp_path.iterdir()) == [path]
    assert len(predicted) == 1


@pytest.mark.skipif(
    os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1", reason="Requires optional torchvision runtime"
)
def test_coverage_matches_actual_native_resize_and_center_crop():
    from torchvision import transforms

    for size in [(323, 271), (1600, 400), (400, 1600), (64, 64)]:
        image = Image.new("RGB", size)
        resized = transforms.Resize(256)(image)
        measured = model_coverage(*size)
        assert measured["resized_size"] == list(resized.size)
        assert transforms.CenterCrop(224)(resized).size == (224, 224)
