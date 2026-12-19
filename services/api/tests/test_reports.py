import hashlib
import io
import json
import time
import zipfile

import pytest
from pypdf import PdfReader

from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .test_analysis import start


def analyzed(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    return receipt, run, worker


def queue(client, receipt, run, key="report-retry-key"):
    response = client.post(
        "/v1/reports",
        json={"analysis_id": run["analysis_id"]},
        headers={**authorization(receipt), "Idempotency-Key": key},
    )
    assert response.status_code == 202, response.text
    return response.json()


def test_real_pdf_json_bundle_receipt_versions_and_access(client, app, tmp_path):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    assert queue(client, receipt, run)["report_id"] == report["report_id"]
    base = f"/v1/reports/{report['report_id']}"
    assert client.get(base + "/pdf", headers=authorization(receipt)).status_code == 409
    assert worker.process_one()
    ready = client.get(base, headers=authorization(receipt)).json()
    assert ready["status"] == "READY"
    bundle = client.get(base + "/bundle", headers=authorization(receipt))
    assert hashlib.sha256(bundle.content).hexdigest() == bundle.headers["x-artifact-sha256"]
    assert client.get(base + "/bundle", headers=authorization(receipt)).content == bundle.content
    from scripts.verify_report_bundle import verify

    exported = tmp_path / "reviewer.zip"
    exported.write_bytes(bundle.content)
    assert verify(exported)["status"] == "BYTE_AND_REFERENCE_CHECKS_PASSED"
    with zipfile.ZipFile(io.BytesIO(bundle.content)) as archive:
        assert set(archive.namelist()) == {"report.pdf", "report.json", "receipt.json"}
        manifest = json.loads(archive.read("receipt.json"))
        for name, entry in manifest["artifacts"].items():
            payload = archive.read(name)
            assert hashlib.sha256(payload).hexdigest() == entry["sha256"]
            assert len(payload) == entry["size"]
        text = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(archive.read("report.pdf"))).pages)
        assert receipt["sha256"][:12] in text
        assert ready["pdf_sha256"] not in text
        assert "It cannot prove how this image was made" in text
        assert "They cannot identify its origin" in " ".join(text.split())
        assert "Sources used in this report" in text
        normalized = " ".join(text.split())
        assert "Soko-786" in normalized
        assert "unchanged OwensLab commfor-224 classifier" in normalized
        assert 2 <= len(PdfReader(io.BytesIO(archive.read("report.pdf"))).pages) <= 4
        assert text.index("Evidence in favour") < text.index("Evidence against") < text.index("Technical appendix")
        assert text.index("01 / Result") < text.index("Next action") < text.index("Evidence in favour")
        snapshot = json.loads(archive.read("report.json"))
        assert snapshot["schema_version"] == "report-v14"
        assert snapshot["reader_policy"] == "investigation-reader-v10"
        assert snapshot["reader_document"]["policy"] == "investigation-reader-v10"
        assert len(snapshot["reader_document"]["checks"]) == len(snapshot["analysis"]["stages"])
        assert snapshot["review"]["references"]
        assert all(f["method_configuration_sha256"] for f in snapshot["analysis"]["findings"])
        assert json.loads(archive.read("report.json"))["display_image"]["encoding"] == "base64-jpeg"
        assert any(page.images for page in PdfReader(io.BytesIO(archive.read("report.pdf"))).pages)
        assert "Value: {" not in text
        assert "Paragraph(" not in text and "ParagraphStyle" not in text
        assert receipt["access_token"] not in text
        assert "scope" in json.loads(archive.read("receipt.json"))
        tampered = tmp_path / "tampered.zip"
        with zipfile.ZipFile(tampered, "w") as changed:
            for name in archive.namelist():
                changed.writestr(name, b"tampered" if name == "report.pdf" else archive.read(name))
    with pytest.raises(ValueError, match="Artifact digest or length mismatch"):
        verify(tampered)
    assert client.get(base + "/pdf", headers={"Authorization": "Bearer " + "b" * 43}).status_code == 404
    second = queue(client, receipt, run, "report-new-version")
    assert second["version"] == 2 and second["report_id"] != report["report_id"]
    assert client.get(base, headers=authorization(receipt)).json()["pdf_sha256"] == ready["pdf_sha256"]
    assert (
        client.delete(f"/v1/evidence/{receipt['evidence_id']}", headers=authorization(receipt)).status_code
        == 204
    )
    assert client.get(base + "/bundle", headers=authorization(receipt)).status_code == 404
    with app.state.database.connect() as db:
        assert db.execute("SELECT count(*) FROM reports").fetchone()[0] == 0


def test_report_rejects_unfinished_or_unresolved_analysis(client, app):
    receipt = upload(client).json()
    run = start(client, receipt)
    assert (
        client.post(
            "/v1/reports", json={"analysis_id": run["analysis_id"]}, headers=authorization(receipt)
        ).status_code
        == 409
    )


def test_report_preview_corruption_or_absence_is_explicit(client, app):
    receipt, run, _ = analyzed(client, app)
    preview = app.state.store.preview(receipt["evidence_id"])
    preview.write_bytes(b"corrupt preview")
    response = client.post(
        "/v1/reports", json={"analysis_id": run["analysis_id"]}, headers=authorization(receipt)
    )
    assert response.status_code == 409 and response.json()["code"] == "REPORT_PREVIEW_INVALID"
    preview.unlink()
    response = client.post(
        "/v1/reports", json={"analysis_id": run["analysis_id"]}, headers=authorization(receipt)
    )
    assert response.status_code == 409 and response.json()["code"] == "REPORT_PREVIEW_UNAVAILABLE"


def test_reviewer_note_is_unverified_and_idempotency_protected(client, app):
    receipt, run, worker = analyzed(client, app)
    headers = {**authorization(receipt), "Idempotency-Key": "reviewer-note-qa"}
    body = {
        "analysis_id": run["analysis_id"],
        "reviewer_note": "Requester viewpoint: source history remains to be checked.",
    }
    first = client.post("/v1/reports", json=body, headers=headers)
    assert first.status_code == 202
    assert (
        client.post(
            "/v1/reports", json={**body, "reviewer_note": "Different viewpoint"}, headers=headers
        ).status_code
        == 409
    )
    assert worker.process_one()
    downloaded = client.get(f"/v1/reports/{first.json()['report_id']}/pdf", headers=authorization(receipt))
    text = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(downloaded.content)).pages)
    assert "Reviewer notes / unverified" in text
    assert body["reviewer_note"] in text


def test_report_recovery_is_bounded_and_failure_does_not_change_analysis(client, app):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE reports SET status='RUNNING',lease_until=0,attempts=?", (app.state.settings.max_attempts,)
        )
    assert not worker.process_one()
    info = client.get(f"/v1/reports/{report['report_id']}", headers=authorization(receipt)).json()
    assert info["status"] == "ERROR" and info["reason_code"] == "REPORT_RETRY_EXHAUSTED"
    assert (
        client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()["status"]
        == "PARTIAL"
    )


def test_renderer_treats_markup_as_text_and_has_no_links():
    from services.worker.reporting.render import render_pdf

    hostile = '<a href="file:///secret">café</a><script>alert(1)</script>'
    snapshot = {
        "report_id": "qa",
        "version": 1,
        "created_at": time.time(),
        "privacy": "redacted",
        "configuration": {},
        "analysis": {
            "analysis_id": "qa",
            "status": "PARTIAL",
            "original_sha256": "0" * 64,
            "config_sha256": "1" * 64,
            "assessment": {"claims": [{"text": hostile, "finding_ids": ["qa-finding"]}], "limitations": []},
            "stages": [],
            "findings": [
                {
                    "finding_id": "qa-finding",
                    "claim_type": "METADATA_DECLARED",
                    "method_id": "exiftool-allowlist",
                    "method_version": "qa",
                    "summary": hostile,
                    "value": {"fields": {"Make": hostile}},
                    "limitations": [],
                    "input_original_sha256": "0" * 64,
                    "method_configuration_sha256": "1" * 64,
                }
            ],
        },
    }
    pdf = render_pdf(snapshot, "2" * 64)
    reader = PdfReader(io.BytesIO(pdf))
    text = "\n".join(p.extract_text() for p in reader.pages)
    assert "café" in text and "<script>" in text
    assert all(not page.get("/Annots") for page in reader.pages)
    assert not reader.trailer["/Root"].get("/OpenAction")
