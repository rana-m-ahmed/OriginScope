"""Shared web/PDF document custody, scoped interpretation and rendering regressions."""

import copy
import hashlib
import io
import json

import pytest
from pypdf import PdfReader
from pypdf.generic import ContentStream

from services.api.app.report_document import build_document, snapshot_document
from services.worker.reporting.render import render_pdf

from .conftest import authorization
from .test_reports import analyzed, queue


def ready(client, app):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    assert worker.process_one()
    base = "/v1/reports/" + report["report_id"]
    snapshot = client.get(base + "/json", headers=authorization(receipt)).json()
    return receipt, report, base, snapshot


def test_document_requires_ready_authorized_report_and_matches_frozen_json(client, app):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    path = "/v1/reports/" + report["report_id"] + "/document"
    assert client.get(path, headers=authorization(receipt)).status_code == 409
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer " + "b" * 43}).status_code == 404
    assert worker.process_one()
    response = client.get(path, headers=authorization(receipt))
    assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
    value = response.json()
    snapshot = client.get(path.removesuffix("document") + "json", headers=authorization(receipt)).json()
    assert value["document"] == snapshot["reader_document"]
    assert value["case_id"] is None
    assert value["display_image"] == snapshot["display_image"]
    ids = {f["finding_id"] for f in snapshot["analysis"]["findings"]}
    refs = {r["reference_id"] for r in value["document"]["references"]}
    for item in (
        value["document"]["evidence"] + value["document"]["exhibits"] + value["document"]["measurements"]
    ):
        assert item["finding_ids"] and set(item["finding_ids"]) <= ids
        assert item["reference_ids"] and set(item["reference_ids"]) <= refs
    checked = set()
    for check in value["document"]["checks"]:
        assert set(check["finding_ids"]) <= ids
        assert set(check["reference_ids"]) <= refs
        if check["status"] == "COMPLETED":
            assert check["finding_ids"]
            checked.update(check["finding_ids"])
    assert checked == ids
    detector_check = next(row for row in value["document"]["checks"] if row["check_key"] == "cf224")
    assert detector_check["title"] == "Soko-786 AI detector"
    assert detector_check["status"] == "UNSUPPORTED"
    assert "not available" in detector_check["result"]
    secondary_check = next(row for row in value["document"]["checks"] if row["check_key"] == "dinov3")
    assert secondary_check["title"] == "DINOv3-L LoRA AI detector"
    assert secondary_check["status"] == "UNSUPPORTED"
    assert value["document"]["policy"] == "investigation-reader-v10"
    assert not detector_check["finding_ids"]
    assert not value["document"]["reading"]["observations"]
    assert "Coverage is limited" in value["document"]["reading"]["scope"]
    assert receipt["access_token"] not in response.text
    before = response.content
    with app.state.database.transaction() as db:
        finding = db.execute(
            "SELECT finding_id,payload FROM findings WHERE analysis_id=? LIMIT 1", (run["analysis_id"],)
        ).fetchone()
        changed = json.loads(finding["payload"])
        changed["summary"] = "Changed live finding after report creation"
        db.execute(
            "UPDATE findings SET payload=? WHERE finding_id=?",
            (json.dumps(changed), finding["finding_id"]),
        )
        assert (
            "Changed live finding"
            in db.execute(
                "SELECT payload FROM findings WHERE finding_id=?", (finding["finding_id"],)
            ).fetchone()[0]
        )
    assert client.get(path, headers=authorization(receipt)).content == before


def test_legacy_revision_keeps_its_pdf_and_does_not_synthesize_a_new_reader(client, app):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    with app.state.database.transaction() as db:
        row = db.execute("SELECT snapshot FROM reports WHERE report_id=?", (report["report_id"],)).fetchone()
        snapshot = json.loads(row[0])
        snapshot["schema_version"] = "report-v5"
        snapshot["reader_policy"] = "compact-reader-v1"
        snapshot.pop("reader_document")
        raw = json.dumps(snapshot, ensure_ascii=False).encode()
        db.execute(
            "UPDATE reports SET snapshot=?,snapshot_sha256=? WHERE report_id=?",
            (raw, hashlib.sha256(raw).hexdigest(), report["report_id"]),
        )
    assert worker.process_one()
    base = "/v1/reports/" + report["report_id"]
    pdf = client.get(base + "/pdf", headers=authorization(receipt)).content
    assert len(PdfReader(io.BytesIO(pdf)).pages) == 2
    response = client.get(base + "/document", headers=authorization(receipt))
    assert response.status_code == 409 and response.json()["code"] == "LEGACY_REPORT_FORMAT"
    assert client.get(base + "/pdf", headers=authorization(receipt)).content == pdf


def test_reader_cannot_change_interpretation_or_invent_evidence(client, app):
    _, _, _, snapshot = ready(client, app)
    altered = copy.deepcopy(snapshot)
    altered["reader_document"]["evidence"][0]["finding_ids"] = ["made-up"]
    with pytest.raises(ValueError, match="UNRESOLVED_READER_EVIDENCE"):
        snapshot_document(altered)
    altered = copy.deepcopy(snapshot)
    altered["reader_document"]["explanation"] = "Fabricated origin conclusion"
    with pytest.raises(ValueError, match="READER_DOCUMENT_MISMATCH"):
        render_pdf(altered, "0" * 64)


def test_prior_reader_snapshot_preserves_its_projection_and_print_style(client, app):
    _, _, _, snapshot = ready(client, app)
    snapshot["schema_version"], snapshot["reader_policy"] = "report-v6", "investigation-reader-v1"
    document = build_document(snapshot)
    snapshot["reader_document"] = document.model_dump()
    for exhibit in snapshot["reader_document"]["exhibits"]:
        exhibit.pop("regions", None)
    assert snapshot_document(snapshot) == document
    reader = PdfReader(io.BytesIO(render_pdf(snapshot, "0" * 64)))
    assert "What supports this result" in reader.pages[0].extract_text()
    names = [
        str(font.get_object().get("/BaseFont")) for font in reader.pages[0]["/Resources"]["/Font"].values()
    ]
    assert any("SourceSerif4" in name for name in names)


def test_previous_plain_language_report_retains_its_original_headline(client, app):
    _, _, _, snapshot = ready(client, app)
    assert snapshot["reader_document"]["title"] == "Unclear"
    assert "did not run" in snapshot["reader_document"]["explanation"]
    assert all(e["kind"] != "coverage" for e in snapshot["reader_document"]["exhibits"])
    snapshot["schema_version"], snapshot["reader_policy"] = "report-v7", "investigation-reader-v2"
    snapshot["reader_document"] = build_document(snapshot).model_dump()
    restored = snapshot_document(snapshot)
    assert restored.title == "We aren’t sure about this one"
    assert "did not run" not in restored.explanation


def test_report_picture_has_real_placement_and_embedded_readable_fonts(client, app):
    receipt, _, base, snapshot = ready(client, app)
    pdf = client.get(base + "/pdf", headers=authorization(receipt)).content
    reader = PdfReader(io.BytesIO(pdf))
    assert 2 <= len(reader.pages) <= 4
    first = reader.pages[0]
    assert first.images and any(image.image.width > 0 for image in first.images)
    operations = ContentStream(first["/Contents"], reader).operations
    assert any(
        operator == b"cm" and float(values[0]) > 100 and float(values[3]) > 100
        for values, operator in operations
    )
    names = [
        str(font.get_object().get("/BaseFont"))
        for page in reader.pages
        for font in page["/Resources"]["/Font"].values()
    ]
    assert any("SourceSans3" in name for name in names)
    assert all(not page.get("/Annots") for page in reader.pages)
    text = " ".join(page.extract_text() for page in reader.pages)
    assert snapshot["reader_document"]["title"] in text
    assert "Sources used in this report" in text


def test_long_hostile_and_unsupported_script_notes_remain_explicit_and_complete(client, app):
    _, _, _, snapshot = ready(client, app)
    snapshot["reviewer_note"] = "<script>alert('text only')</script> " * 50
    snapshot["case_context"] = {"notes": [{"text": "\u754c" * 1000}] * 8}
    snapshot["reader_document"] = build_document(snapshot).model_dump()
    raw = json.dumps(snapshot, ensure_ascii=False).encode()
    pdf = render_pdf(snapshot, hashlib.sha256(raw).hexdigest())
    reader = PdfReader(io.BytesIO(pdf))
    text = " ".join(p.extract_text() for p in reader.pages)
    assert "<script>" in text
    assert "unsupported by the PDF font" in text and "Note excerpts shown" in text
    assert len(snapshot["reader_document"]["notes"]) == 9
    assert not any(p.get("/Annots") for p in reader.pages)


def test_archived_cf224_result_is_printed_without_turning_into_an_origin_decision():
    from pathlib import Path

    from services.api.app.interpretation import review
    from services.api.app.verdict import verdict

    archive = (
        Path(__file__).resolve().parents[3] / "docs/implementation_reports/sample-consumer-report/report.json"
    )
    snapshot = json.loads(archive.read_bytes())
    snapshot.update(schema_version="report-v11", reader_policy="investigation-reader-v5")
    analysis = snapshot["analysis"]
    analysis["assessment"]["verdict"] = verdict(
        analysis["findings"], analysis["status"], "origin-verdict-v1"
    ).model_dump()
    snapshot["review"] = review(analysis["findings"], analysis["stages"])
    signal = next(f for f in analysis["findings"] if f["claim_type"] == "MODEL_ORIGIN_SIGNAL")
    score = f"{signal['value']['sigmoid_score']:.6g}"
    document = build_document(snapshot)
    assert document.title == "Unclear"
    assert document.detector_status == "Experimental response recorded"
    item = next(row for row in document.evidence if row.evidence_key == "detector")
    assert item.finding_ids == [signal["finding_id"]]
    assert score in item.status
    snapshot["reader_document"] = document.model_dump()
    page = PdfReader(io.BytesIO(render_pdf(snapshot, "0" * 64))).pages[0]
    assert f"Model response {score}" in " ".join(page.extract_text().split())


def test_current_report_lists_each_check_and_preserves_the_detector_outcome():
    from pathlib import Path

    from services.api.app.interpretation import review
    from services.api.app.verdict import verdict

    archive = (
        Path(__file__).resolve().parents[3] / "docs/implementation_reports/sample-consumer-report/report.json"
    )
    snapshot = json.loads(archive.read_bytes())
    snapshot.update(schema_version="report-v11", reader_policy="investigation-reader-v7")
    analysis = snapshot["analysis"]
    analysis["assessment"]["verdict"] = verdict(analysis["findings"], analysis["status"]).model_dump()
    snapshot["review"] = review(analysis["findings"], analysis["stages"])
    snapshot["reader_document"] = build_document(snapshot).model_dump()

    document = snapshot_document(snapshot)
    assert [row.check_key for row in document.checks] == [
        stage["name"] for stage in analysis["stages"]
    ]
    signal = next(f for f in analysis["findings"] if f["claim_type"] == "MODEL_ORIGIN_SIGNAL")
    score = f"{signal['value']['sigmoid_score']:.6g}"
    detector_check = next(row for row in document.checks if row.check_key == "cf224")
    assert detector_check.status == "COMPLETED"
    assert detector_check.finding_ids == [signal["finding_id"]]
    assert score in detector_check.result

    reader = PdfReader(io.BytesIO(render_pdf(snapshot, "0" * 64)))
    text = " ".join(page.extract_text() for page in reader.pages)
    assert "Requested checks" in text
    assert "CF-224 AI detector" in text
    assert score in text


def test_reader_v6_snapshots_keep_their_frozen_projection(client, app):
    _, _, _, snapshot = ready(client, app)
    snapshot["reader_policy"] = "investigation-reader-v6"
    snapshot["reader_document"] = build_document(snapshot).model_dump()
    document = snapshot_document(snapshot)
    assert document.policy == "investigation-reader-v6"
    assert document.checks == []
    assert "0.60 or above" in document.decision_policy


def test_oriented_pair_projects_to_the_same_display_regions():
    from services.api.app.report_findings import preview_pair

    observation = {
        "exif_orientation": 6,
        "shape": [800, 400],
        "region_pairs": [{"region_a": [80, 40, 160, 80], "region_b": [400, 160, 80, 120]}],
    }
    first, second = preview_pair(observation)
    assert first == pytest.approx({"x": 0.7, "y": 0.1, "width": 0.2, "height": 0.2})
    assert second == pytest.approx({"x": 0.3, "y": 0.5, "width": 0.3, "height": 0.1})
    observation.pop("exif_orientation")
    assert preview_pair(observation) is None


def test_brief_pdf_renders_coverage_exhibit_in_isolated_child_process(client, app):
    import subprocess
    import sys

    _, _, _, snapshot = ready(client, app)
    analysis = snapshot["analysis"]
    technical = next(f for f in analysis["findings"] if f["method_id"] == "bounded-raster-diagnostics")
    technical["value"]["model_input_geometry"] = {
        "encoded_size": [640, 480],
        "encoded_region": {"x": 80, "y": 0, "width": 480, "height": 480},
        "geometric_area_fraction": 0.75,
    }
    cf224_stage = next(s for s in analysis["stages"] if s["name"] == "cf224")
    cf224_stage["status"] = "COMPLETED"
    cf224_stage["reason_code"] = None
    analysis["findings"].append(
        {
            "finding_id": "00000000-0000-0000-0000-00000000cf24",
            "analysis_id": analysis["analysis_id"],
            "evidence_id": analysis["evidence_id"],
            "channel": "statistical",
            "claim_type": "MODEL_ORIGIN_SIGNAL",
            "method_id": "commfor-224",
            "method_version": "test-rev",
            "input_original_sha256": analysis["original_sha256"],
            "method_configuration_sha256": technical["method_configuration_sha256"],
            "observed_at": technical["observed_at"],
            "summary": "CF-224 test signal.",
            "value": {"raw_logit": -2.0, "sigmoid_score": 0.1192029, "score_direction": "higher_is_synthetic"},
            "limitations": ["Test fixture only."],
        }
    )
    from services.api.app.interpretation import review

    snapshot["review"] = review(analysis["findings"], analysis["stages"])
    snapshot["reader_document"] = build_document(snapshot).model_dump()
    assert any(ex["kind"] == "coverage" for ex in snapshot["reader_document"]["exhibits"])
    raw = json.dumps(snapshot, ensure_ascii=False).encode()
    payload = json.dumps({"snapshot": snapshot, "snapshot_sha256": hashlib.sha256(raw).hexdigest()}).encode()
    completed = subprocess.run(
        [sys.executable, "-m", "services.worker.reporting.render"],
        input=payload,
        capture_output=True,
        check=True,
    )
    reader = PdfReader(io.BytesIO(completed.stdout))
    assert "75%" in " ".join(p.extract_text() for p in reader.pages)


def test_visual_signed_record_separates_trust_claim_and_counterevidence():
    from pathlib import Path

    from services.api.app.interpretation import review
    from services.api.app.source_types import PREFIXES
    from services.api.app.verdict import verdict

    archive = Path("docs/implementation_reports/sample-consumer-report/report.json")
    snapshot = json.loads(archive.read_bytes())
    snapshot.update(schema_version="report-v14", reader_policy="investigation-reader-v10")
    analysis = snapshot["analysis"]
    findings = analysis["findings"]
    record = next(f["value"] for f in findings if f["claim_type"] == "PROVENANCE_PRESENCE")

    def project():
        analysis["assessment"]["verdict"] = verdict(findings, analysis["status"]).model_dump()
        snapshot["review"] = review(findings, analysis["stages"])
        return build_document(snapshot)

    original = project()
    signed, = original.reading.observations
    assert signed.direction == "support"
    assert signed.steps[0].value == analysis["original_sha256"][:12]
    assert signed.steps[2].value == "Not trusted under policy"
    assert signed.steps[3].value == "AI creation"
    record["assertions"] = [{"actions": [
        {"action": "c2pa.created", "digitalSourceType": PREFIXES[0] + "digitalCapture"},
    ]}]
    assert not project().reading.observations
    record["trust"] = "TRUSTED_UNDER_POLICY"
    trusted = project()
    assert "camera capture" in trusted.explanation.lower()
    capture, = trusted.reading.observations
    assert capture.direction == "challenge"
    assert capture.steps[-1].value == "Camera capture"
    record["assertions"][0]["actions"].append(
        {"action": "c2pa.created", "digitalSourceType": PREFIXES[0] + "trainedAlgorithmicMedia"}
    )
    assert {item.direction for item in project().reading.observations} == {"support", "challenge"}


def test_v10_theme_is_frozen_and_landing_preview_matches_archived_fixture():
    from pathlib import Path

    from services.api.app.interpretation import review
    from services.api.app.verdict import verdict
    from services.worker.reporting.brief import THEMES

    root = Path(__file__).resolve().parents[3]
    theme = json.loads((root / "packages/report-theme/tokens-v6.json").read_bytes())
    assert THEMES["investigation-reader-v10"] == theme == THEMES["investigation-reader-v8"]
    web = (root / "apps/web/components/report-viewer.tsx").read_text(encoding="utf-8")
    assert 'import evidenceTheme from "../../../packages/report-theme/tokens-v6.json"' in web
    assert 'doc?.policy === "investigation-reader-v10" ? evidenceTheme' in web
    raw = (root / "docs/implementation_reports/sample-consumer-report/report.json").read_bytes()
    fixture = json.loads(raw)
    preview = json.loads((root / "apps/web/components/example-reading.json").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == preview["fixture_sha256"]
    assert fixture["display_image"]["sha256"] == preview["image_sha256"]
    fixture.update(schema_version="report-v14", reader_policy="investigation-reader-v10")
    analysis = fixture["analysis"]
    analysis["assessment"]["verdict"] = verdict(analysis["findings"], analysis["status"]).model_dump()
    fixture["review"] = review(analysis["findings"], analysis["stages"])
    document = build_document(fixture)
    assert preview["title"] == document.title
    assert preview["observations"] == [o.model_dump() for o in document.reading.observations]


def test_landing_plate_uses_exact_bundled_measurements():
    from pathlib import Path

    from PIL import Image

    from services.worker.forensics.regions import inspect_regions

    root = Path(__file__).resolve().parents[3]
    image = root / "apps/web/public/art/wing-study-700.webp"
    stored = json.loads((root / "apps/web/components/example-plate-measurements.json").read_bytes())
    assert hashlib.sha256(image.read_bytes()).hexdigest() == stored["sha256"]
    with Image.open(image) as raster:
        assert raster.size == (stored["width"], stored["height"])
        measured = inspect_regions(raster)
    assert measured["recipe"]["id"] == stored["recipe"]
    for expected, actual in zip(stored["regions"], measured["regions"], strict=True):
        assert expected["rms"] == actual["residual_rms"]
        box = actual["region"]
        assert expected["box"] == {
            "x": box["x"] / stored["width"], "y": box["y"] / stored["height"],
            "w": box["width"] / stored["width"], "h": box["height"] / stored["height"],
        }
