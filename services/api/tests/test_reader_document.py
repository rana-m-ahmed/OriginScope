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
    assert value["display_image"] == snapshot["display_image"]
    ids = {f["finding_id"] for f in snapshot["analysis"]["findings"]}
    refs = {r["reference_id"] for r in value["document"]["references"]}
    for item in (
        value["document"]["evidence"] + value["document"]["exhibits"] + value["document"]["measurements"]
    ):
        assert item["finding_ids"] and set(item["finding_ids"]) <= ids
        assert item["reference_ids"] and set(item["reference_ids"]) <= refs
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
    assert any("SourceSans3" in name for name in names) and any("SourceSerif4" in name for name in names)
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
