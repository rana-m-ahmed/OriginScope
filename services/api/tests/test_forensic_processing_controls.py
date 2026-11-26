"""Known-pattern and codec controls. Fixture model responses only exercise orchestration."""

import hashlib
import math

import pytest
from PIL import Image

from services.api.app import analysis, model_registry
from services.worker.forensics import stability
from services.worker.forensics.regions import inspect_regions
from services.worker.forensics.technical import inspect_technical
from services.worker.inference.base import ModelResult
from services.worker.processes import ProcessFailure

from .conftest import authorization, image_bytes, upload
from .test_analysis import start, worker
from .test_diagnostics import FixtureOnlyAdapter


@pytest.mark.parametrize("phase", [0, 3])
def test_native_phase_detects_aligned_and_shifted_grid_with_equal_support(phase):
    width, height = 319, 293
    image = Image.frombytes(
        "L",
        (width, height),
        bytes(80 * (((x - phase) // 8) % 2) for y in range(height) for x in range(width)),
    )
    result = inspect_regions(image)
    assert result["sampled_pixels"] == 5 * 96**2
    for window in result["regions"]:
        assert window["horizontal"]["samples_per_phase"] == 96 * 11
        assert window["horizontal"]["peak_phases"] == [phase]
        assert window["horizontal"]["phase_mae"][phase] == 80
        assert window["horizontal"]["encoded_boundary_excess_mae"] == pytest.approx(
            80 if not phase else -80 / 7
        )
        assert window["vertical"]["peak_phases"] == []
        assert window["vertical"]["status"] == "ZERO_ADJACENT_DIFFERENCE"


def test_flat_tiny_and_locally_textured_regions_have_explicit_results():
    image = Image.new("RGB", (200, 200), (100, 100, 100))
    flat = inspect_regions(image)
    assert all(region["residual_rms"] == 0 for region in flat["regions"])
    image.paste(Image.frombytes("L", (64, 64), bytes(255 * (i % 2) for i in range(64**2))), (0, 0))
    regions = inspect_regions(image)["regions"]
    assert regions[0]["residual_rms"] == 127.5
    assert all(region["residual_rms"] == 0 for region in regions[1:])
    tiny = inspect_regions(Image.new("RGB", (47, 240)))
    assert tiny["status"] == "INSUFFICIENT_REGION" and tiny["regions"] == []


@pytest.mark.parametrize("mode", ["RGB", "RGBA", "L"])
def test_new_recipe_preserves_existing_measurements(tmp_path, mode):
    path = tmp_path / "pattern.png"
    Image.linear_gradient("L").resize((513, 321)).convert(mode).save(path)
    old = inspect_technical(path, "bounded-raster-v3")
    new = inspect_technical(path, "bounded-raster-v4")
    assert new.pop("native_region_diagnostics")["status"] == "MEASURED"
    new["recipe"]["id"] = old["recipe"]["id"]
    assert new == old


def test_new_quick_intent_publishes_native_region_context(client, app):
    receipt = upload(client, content=image_bytes(size=(347, 289))).json()
    run = start(client, receipt)
    assert worker(app).process_one()
    export = client.get(f"/v1/analyses/{run['analysis_id']}/export", headers=authorization(receipt))
    assert export.status_code == 200
    finding = next(
        item for item in export.json()["findings"] if item["method_id"] == "bounded-raster-diagnostics"
    )
    assert finding["method_version"] == "v5"
    assert len(finding["value"]["native_region_diagnostics"]["regions"]) == 5


class InspectingAdapter(FixtureOnlyAdapter):
    def __init__(self):
        self.views = []

    def predict(self, path, *, deadline=None):
        with Image.open(path) as image:
            self.views.append((image.format, image.size, image.tobytes(), deadline))
        raw_logit = len(self.views) / 2
        return ModelResult(raw_logit, 1 / (1 + math.exp(-raw_logit)), 0.001, "fixture", "fixture")


def run_controls(path, adapter, **kwargs):
    return stability.inspect_stability(
        path,
        adapter,
        path.parent,
        {"raw_logit": 0, "sigmoid_score": 0.5},
        kwargs.pop("check_cancel", lambda: None),
        recipe_id=stability.CONTROLLED_RECIPE_ID,
        **kwargs,
    )


def test_control_encodings_use_matched_dimensions_and_one_deadline(tmp_path):
    path = tmp_path / "source.png"
    original = Image.linear_gradient("L").resize((123, 81)).convert("RGB")
    original.save(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    adapter = InspectingAdapter()
    result = run_controls(path, adapter, expected_sha256=digest)
    assert [view[0] for view in adapter.views] == ["JPEG", "JPEG", "JPEG", "PNG", "WEBP"]
    jpeg, png, webp = adapter.views[2:]
    assert png[1] == jpeg[1] == (92, 61)
    assert png[2] == original.resize(png[1], Image.Resampling.LANCZOS).tobytes()
    assert webp[1] == original.size
    assert len({view[3] for view in adapter.views}) == 1
    assert len(result["rows"]) == 4 and result["unique_source_images"] == 1
    png_test, webp_test = result["controlled_tests"]
    assert png_test["matched_jpeg_raw_logit_delta"] == -0.5
    assert webp_test["parameters"]["webp_quality"] == 60
    assert png_test["status"] == webp_test["status"] == "COMPLETED"
    assert result["parent_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest() == digest
    assert list(tmp_path.iterdir()) == [path]


def test_optional_timeout_retains_primary_rows_and_cleans_up(tmp_path, monkeypatch):
    path = tmp_path / "source.png"
    Image.new("RGB", (64, 64)).save(path)
    clock = [10]
    monkeypatch.setattr(stability.time, "perf_counter", lambda: clock[0])

    class TimeOutAdapter(InspectingAdapter):
        def predict(self, derived, *, deadline):
            if derived.suffix == ".png":
                clock[0] = deadline
                raise ProcessFailure("MODEL_TIMEOUT")
            return super().predict(derived, deadline=deadline)

    result = run_controls(path, TimeOutAdapter())
    assert len(result["rows"]) == 4
    assert result["controlled_tests"] == [
        {"transform_id": "resize75_png", "status": "ERROR", "reason_code": "MODEL_TIMEOUT"},
        {"transform_id": "webp_q60", "status": "SKIPPED", "reason_code": "DEEP_TIME_BUDGET_EXCEEDED"},
    ]
    assert list(tmp_path.iterdir()) == [path]


def test_deep_rejects_input_different_from_baseline_digest(tmp_path):
    path = tmp_path / "source.png"
    Image.new("RGB", (64, 64)).save(path)
    adapter = InspectingAdapter()
    with pytest.raises(ProcessFailure, match="CHECKSUM_MISMATCH"):
        run_controls(path, adapter, expected_sha256="0" * 64)
    assert adapter.views == []


def test_new_deep_intent_persists_controls_beside_the_baseline(client, app, monkeypatch):
    # Stub qualification and native responses only in this fixture. The API,
    # lease, image encoders and finding persistence follow the normal path.
    def fixture_qualification(settings):
        return {"weights_revision": "fixture-only"}

    monkeypatch.setattr(analysis, "qualification", fixture_qualification)
    monkeypatch.setattr(model_registry, "qualification", fixture_qualification)
    receipt = upload(client, content=image_bytes(size=(128, 96))).json()
    queued = client.post(
        "/v1/analyses",
        json={"evidence_id": receipt["evidence_id"], "mode": "deep"},
        headers=authorization(receipt),
    )
    assert queued.status_code == 202
    processing_worker = worker(app)
    processing_worker.cf224 = InspectingAdapter()
    assert processing_worker.process_one()
    result = client.get(
        f"/v1/analyses/{queued.json()['analysis_id']}/export", headers=authorization(receipt)
    ).json()
    findings = {item["claim_type"]: item for item in result["findings"]}
    baseline = findings["MODEL_ORIGIN_SIGNAL"]["value"]
    diagnostic = findings["PROCESSING_SENSITIVITY"]
    assert diagnostic["method_version"] == "v4"
    assert diagnostic["value"]["rows"][0]["raw_logit"] == baseline["raw_logit"]
    assert diagnostic["value"]["threshold_policy"] is None
    assert [row["status"] for row in diagnostic["value"]["controlled_tests"]] == ["COMPLETED", "COMPLETED"]
