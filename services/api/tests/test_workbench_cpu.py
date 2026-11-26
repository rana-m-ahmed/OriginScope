"""Regression for bounded CPU research findings and C2PA decision coverage."""

import io
from random import Random

import pytest
from PIL import Image, ImageDraw

from services.api.app.origin_summary import summarize_origin
from services.api.app.verdict import verdict
from services.worker.forensics.provenance import PROFILE, normalize
from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .test_reports import queue

AI_SOURCE = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"


def repeated_texture():
    random = Random(720)
    image = Image.new("RGB", (440, 320), "gray")
    patch = Image.new("RGB", (132, 116), "navy")
    draw = ImageDraw.Draw(patch)
    for _ in range(95):
        x, y = random.randrange(125), random.randrange(108)
        color = tuple(random.randrange(256) for _ in range(3))
        draw.ellipse((x, y, x + random.randrange(3, 15), y + random.randrange(4, 19)), fill=color)
    image.paste(patch, (17, 25))
    image.paste(patch, (259, 179))
    return image


@pytest.mark.parametrize("kind", ["JPEG", "PNG"])
def test_deep_cpu_worker_report_and_assessment(client, app, kind):
    pytest.importorskip("cv2")
    pytest.importorskip("jpeglib")
    encoded = io.BytesIO()
    repeated_texture().save(encoded, format=kind, quality=96)
    media = "image/jpeg" if kind == "JPEG" else "image/png"
    receipt = upload(client, content=encoded.getvalue(), media=media).json()
    body = {"evidence_id": receipt["evidence_id"], "mode": "deep"}
    headers = {**authorization(receipt), "Idempotency-Key": "cpu-deep"}
    first = client.post("/v1/analyses", json=body, headers=headers).json()
    assert client.post("/v1/analyses", json=body, headers=headers).json() == first
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    result = client.get(f"/v1/analyses/{first['analysis_id']}", headers=headers).json()
    stages = {entry["name"]: entry["status"] for entry in result["stages"]}
    assert stages["jpeg_coefficients"] == ("COMPLETED" if kind == "JPEG" else "NOT_APPLICABLE")
    assert stages["copy_move"] == "COMPLETED"
    assert result["assessment"]["origin_summary"]["title"] == "Unclear"
    findings = {item["claim_type"]: item for item in result["findings"]}
    assert "MODEL_ORIGIN_SIGNAL" not in findings
    pairs = findings["REGION_CORRESPONDENCE"]["value"]["region_pairs"]
    assert pairs and abs(pairs[0]["a_to_b_affine"][0][2] - 242) < 3
    assert abs(pairs[0]["a_to_b_affine"][1][2] - 154) < 3
    if kind == "JPEG":
        region = findings["JPEG_COEFFICIENT_CONTEXT"]["value"]["regions"][0]
        assert region["blocks"] == 55 * 40
        histogram = region["measurements"][0]["histogram_minus_32_to_32"]
        assert sum(histogram) == region["blocks"]
        shifted = findings["JPEG_COEFFICIENT_CONTEXT"]["value"]["shifted_grid_probe"]
        assert len({(row["offset_x"], row["offset_y"]) for row in shifted["grid"]}) == 64
    report = queue(client, receipt, first)
    assert worker.process_one()
    path = f"/v1/reports/{report['report_id']}/json"
    artifact = client.get(path, headers=headers)
    assert artifact.status_code == 200, (
        artifact.text,
        client.get(path.removesuffix("/json"), headers=headers).json(),
    )
    exported = artifact.json()
    assert "correspondences" in {row["evidence_key"] for row in exported["reader_document"]["evidence"]}
    assert any(
        group["mechanism"] == "Geometric correspondence"
        for group in exported["analysis"]["assessment"]["evidence_groups"]
    )


@pytest.mark.parametrize("case", ["unrecognized", "unsupported-version", "partial-list"])
def test_signed_claim_coverage_never_promotes_an_uninterpreted_action(case):
    action = {"action": "c2pa.created", "digitalSourceType": AI_SOURCE}
    declaration = {"label": "c2pa.actions", "data": {"actions": [action]}}
    assertions = {
        "unrecognized": [{**declaration, "label": "fixture.custom"}],
        "unsupported-version": [declaration, {"label": "c2pa.actions.v99", "data": {}}],
        "partial-list": [declaration, *([{"label": "fixture.other"}] * 51)],
    }[case]
    codes = ("claimSignature.validated", "assertion.dataHash.match", "signingCredential.trusted")
    record = normalize(
        {
            "active_manifest": "test",
            "manifests": {"test": {"assertions": assertions}},
            "validation_results": {"activeManifest": {"success": [{"code": code} for code in codes]}},
        },
        {"adapter_id": PROFILE, "sdk_version": "fixture", "policy_id": "fixture", "anchors_sha256": "0" * 64},
    )
    findings = [
        {"finding_id": "original", "claim_type": "BYTE_INTEGRITY", "value": {}},
        {"finding_id": "signed", "claim_type": "PROVENANCE_PRESENCE", "value": record.model_dump()},
    ]
    assert record.checks.signature == record.checks.asset_binding == "VALID"
    assert record.checks.revocation == "UNKNOWN"
    decision = verdict(findings).model_dump()
    assert summarize_origin(findings, "COMPLETED", decision).title == "Unclear"


def test_correspondence_controls_do_not_call_regular_grid_a_copy(tmp_path):
    pytest.importorskip("cv2")
    from services.worker.forensics.copy_move import inspect

    image = Image.new("L", (340, 340), 25)
    draw = ImageDraw.Draw(image)
    for y in range(10, 320, 24):
        for x in range(10, 320, 24):
            draw.rectangle((x, y, x + 14, y + 14), fill=220)
    path = tmp_path / "regular-grid.png"
    image.save(path)
    assert inspect(path)["status"] != "REGION_PAIRS_MEASURED"


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_container_inventory_observes_admitted_file_headers(tmp_path, fmt):
    from services.worker.forensics.container import inspect

    path = tmp_path / "filename-does-not-matter.raw"
    Image.new("RGB", (65, 48), "red").save(path, format=fmt)
    result = inspect(path)
    assert result["format"] == fmt
    assert result["entries"]
    assert result["state"] == ("FIRST_SCAN_REACHED" if fmt == "JPEG" else "COMPLETE")
    if fmt == "PNG":
        path.write_bytes(path.read_bytes()[:-3])
        assert inspect(path)["state"] == "CHUNK_EXTENT_EXCEEDS_CONTAINER"


def test_metadata_dimension_inconsistency_has_benign_context(tmp_path):
    from services.worker.forensics.metadata import inspect_metadata, tool_info

    if not (tool := tool_info()):
        pytest.skip("Requires local ExifTool")
    path = tmp_path / "metadata.jpg"
    tags = Image.Exif()
    tags[34665] = {40962: 90, 40963: 80}
    Image.new("RGB", (64, 80), "navy").save(path, exif=tags)
    finding = inspect_metadata(path, tool, encoded_size=(64, 80))
    assert [row["declared"] for row in finding["consistency"]] == [90]
    assert "stale tag" in finding["consistency"][0]["context"]


def test_cross_role_donor_and_visual_fingerprint_are_screened():
    from services.api.app.benchmark_preflight import preflight

    from .test_benchmarks import manifest

    dataset = manifest()
    first, second = dataset["images"][:2]
    first.update(parent_id="donor", role="DEVELOPMENT", declared_dhash64="0000000000000000")
    second.update(role="QA_FIXTURE", declared_dhash64="0000000000000003", related_parent_ids=["donor"])
    codes = {row.code for row in preflight(dataset).issues}
    assert {"CROSS_ROLE_LEAKAGE", "CROSS_ROLE_PERCEPTUAL_MATCH"} <= codes
