"""Measurement correctness and report boundaries, with no synthetic origin labels."""

import copy
import hashlib
import io

import pytest
from PIL import Image
from pypdf import PdfReader

from services.api.app.interpretation import review
from services.api.app.report_validation import validate_links
from services.worker.forensics.spatial import inspect_spatial
from services.worker.forensics.technical import inspect_technical
from services.worker.reporting.reader import flags

from .test_interpretation import finding


def ramp(size=(32, 32)):
    image = Image.new("L", size)
    image.putdata([x * 3 + y * 2 for y in range(size[1]) for x in range(size[0])])
    return image


def test_native_plane_has_zero_residual_and_unit_grid_ratios():
    result = inspect_spatial(ramp())
    assert result["residual_rms"] == 0
    assert all(cell["residual_rms"] == 0 for cell in result["cells"])
    assert sum(c["samples"] for c in result["cells"]) == 30 * 30
    assert result["block_grid"]["horizontal"]["ratio"] == 1
    assert result["block_grid"]["vertical"]["ratio"] == 1
    assert result["block_grid"]["horizontal"]["boundary_samples"] == 3 * 32


def test_uniform_region_does_not_turn_zero_baseline_into_a_clean_ratio():
    result = inspect_spatial(Image.new("RGB", (32, 32), (128, 128, 128)))
    assert result["residual_rms"] == 0
    assert result["recompression"]["luminance_mae"] == 0
    for axis in result["block_grid"].values():
        assert axis["ratio"] is None
        assert axis["ratio_status"] == "ZERO_BASELINE_OR_NO_BOUNDARIES"


def test_native_crop_is_bounded_aligned_and_never_resized():
    image = Image.new("L", (517, 389))
    image.putdata([(x * 7 + y * 17) % 256 for y in range(389) for x in range(517)])
    result = inspect_spatial(image)
    assert result["region"] == {"x": 128, "y": 64, "width": 256, "height": 256}
    expected = inspect_spatial(image.crop((128, 64, 384, 320)))
    assert result["cells"] == expected["cells"]
    assert result["block_grid"] == expected["block_grid"]


@pytest.mark.parametrize("size", [(1, 1), (15, 40), (40, 15)])
def test_small_regions_are_explicitly_unmeasured(size):
    result = inspect_spatial(Image.new("RGB", size))
    assert result["status"] == "INSUFFICIENT_REGION"
    assert result["block_grid"] is None and result["recompression"] is None
    assert result["cells"] == []


def test_recipe_version_and_original_bytes_are_preserved(tmp_path):
    path = tmp_path / "fixture.png"
    ramp().save(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    old = inspect_technical(path, "bounded-raster-v1")
    new = inspect_technical(path, "bounded-raster-v2")
    assert "spatial_diagnostics" not in old
    assert old["sample_statistics"] == new["sample_statistics"]
    assert new["recipe"]["id"] == "bounded-raster-v2"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with pytest.raises(ValueError, match="UNKNOWN_TECHNICAL_RECIPE"):
        inspect_technical(path, "arbitrary")


def test_spatial_panel_resolves_evidence_and_references_without_origin_flag():
    source = [
        finding(
            "FILE_STRUCTURAL",
            {"spatial_diagnostics": inspect_spatial(ramp())},
            method="bounded-raster-diagnostics",
        )
    ]
    result = review(source, [])
    assert len(result["panels"]) == 2
    analysis = {"findings": source, "assessment": {"claims": []}}
    validate_links(analysis, result, require_references=True)
    assert flags(analysis, result) == []
    assert all(p["origin_relevance"] == "NO_ORIGIN_CONCLUSION" for p in result["panels"])
    assert "not a physical sensor fingerprint" in result["panels"][1]["meaning"]
    broken = copy.deepcopy(result)
    broken["panels"][0]["reference_ids"] = ["UNKNOWN"]
    with pytest.raises(ValueError, match="UNRESOLVED_REPORT_REFERENCE"):
        validate_links(analysis, broken)
    broken = copy.deepcopy(result)
    broken["conclusion_finding_ids"] = ["missing"]
    with pytest.raises(ValueError, match="UNRESOLVED_REPORT_CONCLUSION"):
        validate_links(analysis, broken)
    broken = copy.deepcopy(result)
    broken["panels"][0]["reference_ids"] = []
    with pytest.raises(ValueError, match="UNRESOLVED_REPORT_REFERENCE"):
        validate_links(analysis, broken, require_references=True)


def test_unresolved_source_is_rejected_before_pdf_rendering():
    from services.worker.reporting.visual_report import render_pdf

    source = [finding("MODEL_ORIGIN_SIGNAL", {"sigmoid_score": 0.2, "raw_logit": -1})]
    result = review(source, [])
    result["panels"][0]["reference_ids"] = ["missing-reference"]
    with pytest.raises(ValueError, match="UNRESOLVED_REPORT_REFERENCE"):
        render_pdf(
            {
                "schema_version": "report-v4",
                "analysis": {"findings": source, "assessment": {"claims": []}},
                "review": result,
            },
            "0" * 64,
        )


@pytest.mark.parametrize(
    "recipe,sampling", [("jpeg90-jpeg70-resize75-v1", 0), ("jpeg420-90-70-resize75-v2", 2)]
)
def test_deep_recipe_encodes_declared_chroma_sampling(tmp_path, recipe, sampling):
    from PIL import JpegImagePlugin

    from services.worker.forensics.stability import inspect_stability

    from .test_diagnostics import FixtureOnlyAdapter

    class InspectEncoding(FixtureOnlyAdapter):
        def predict(self, path):
            with Image.open(path) as image:
                assert JpegImagePlugin.get_sampling(image) == sampling
            return super().predict(path)

    path = tmp_path / "source.png"
    ramp().convert("RGB").save(path)
    result = inspect_stability(
        path,
        InspectEncoding(),
        tmp_path,
        {"raw_logit": 0, "sigmoid_score": 0.5},
        lambda: None,
        recipe_id=recipe,
    )
    assert result["recipe_id"] == recipe
    assert all(
        r["parameters"]["subsampling"] == ("4:2:0" if sampling == 2 else "4:4:4") for r in result["rows"][1:]
    )
    assert list(tmp_path.iterdir()) == [path]


def test_native_context_appears_in_real_queued_report(client, app):
    from services.worker.pipeline import Worker

    from .conftest import authorization, upload
    from .test_analysis import start
    from .test_reports import queue

    encoded = io.BytesIO()
    ramp().save(encoded, format="PNG")
    receipt = upload(client, content=encoded.getvalue()).json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    report = queue(client, receipt, run)
    assert worker.process_one()
    response = client.get("/v1/reports/" + report["report_id"] + "/pdf", headers=authorization(receipt))
    assert response.status_code == 200
    pages = PdfReader(io.BytesIO(response.content)).pages
    text = " ".join(" ".join(p.extract_text().split()) for p in pages)
    assert 2 <= len(pages) <= 4
    assert "Local detail" in text and "JPEG Q90 change" in text and "8-pixel grid" in text
    assert "no validated camera/AI decision boundary" in text
    assert "Undefined: zero baseline" not in text  # linear ramp has defined baselines
    assert "Signer trust not assessed" in text
    assert all(not page.get("/Annots") for page in pages)


def test_textured_preview_raster_is_bounded_without_mutating_source():
    import random

    from services.worker.reporting.visuals import raster

    image = Image.frombytes("RGB", (1254, 1254), random.Random(1729).randbytes(1254 * 1254 * 3))
    before = image.tobytes()
    flowable = raster(image, 205, 160)
    assert flowable.imageWidth <= 410 and flowable.imageHeight <= 320
    assert image.tobytes() == before
    from reportlab.platypus import SimpleDocTemplate

    output = io.BytesIO()
    SimpleDocTemplate(output).build([flowable])
    assert len(output.getvalue()) < 500_000
