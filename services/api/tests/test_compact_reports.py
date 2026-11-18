import hashlib
import io
import json

import pytest
from pypdf import PdfReader

from services.api.app.report_validation import render_request
from services.worker.processes import ProcessFailure

from .conftest import authorization
from .test_reports import analyzed, queue


def test_utf8_transport_does_not_reescape_unicode():
    snapshot = json.dumps({"note": "\u754c" * 200_000}, ensure_ascii=False).encode()
    payload = render_request(snapshot, hashlib.sha256(snapshot).hexdigest())
    assert len(payload) < len(snapshot) + 150
    assert json.loads(payload)["snapshot"]["note"] == "\u754c" * 200_000
    with pytest.raises(ValueError, match="REPORT_INPUT_LIMIT"):
        render_request(b" " * (2 * 1024 * 1024), "0" * 64)


def test_oversize_snapshot_is_rejected_before_queue_commit(client, app, monkeypatch):
    receipt, run, _ = analyzed(client, app)
    monkeypatch.setattr("services.api.app.report_validation.RENDER_INPUT_LIMIT", 100)
    response = client.post(
        "/v1/reports", json={"analysis_id": run["analysis_id"]}, headers=authorization(receipt)
    )
    assert response.status_code == 422 and response.json()["code"] == "REPORT_INPUT_LIMIT"
    with app.state.database.connect() as db:
        assert db.execute("SELECT count(*) FROM reports").fetchone()[0] == 0


def test_transient_render_failure_retries_and_clears_lease(client, app, monkeypatch):
    from services.worker.reporting import jobs

    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    native = jobs.run_bounded
    attempts = []

    def transient(*args, **kwargs):
        attempts.append(1)
        if len(attempts) == 1:
            raise ProcessFailure("PARSER_TIMEOUT")
        return native(*args, **kwargs)

    monkeypatch.setattr(jobs, "run_bounded", transient)
    assert worker.process_one()
    base = f"/v1/reports/{report['report_id']}"
    assert client.get(base, headers=authorization(receipt)).json()["status"] == "QUEUED"
    assert worker.process_one()
    info = client.get(base, headers=authorization(receipt)).json()
    assert info["status"] == "READY" and info["reason_code"] is None
    with app.state.database.connect() as db:
        row = db.execute("SELECT * FROM reports").fetchone()
        assert row["attempts"] == 2 and row["lease_token"] is None and row["lease_until"] is None


def test_bad_renderer_output_cannot_be_published_and_retries_are_bounded(client, app, monkeypatch):
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    monkeypatch.setattr("services.worker.reporting.jobs.run_bounded", lambda *a, **kw: b"corrupt")
    for _ in range(app.state.settings.max_attempts):
        assert worker.process_one()
    assert not worker.process_one()
    info = client.get(f"/v1/reports/{report['report_id']}", headers=authorization(receipt)).json()
    assert info["status"] == "ERROR" and info["reason_code"] == "REPORT_ARTIFACT_INVALID"
    assert (
        client.get(f"/v1/reports/{report['report_id']}/pdf", headers=authorization(receipt)).status_code
        == 409
    )


def test_stale_report_claimant_is_fenced_after_replacement(client, app, monkeypatch):
    from services.worker.reporting import jobs

    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    native = jobs.run_bounded
    replaced = []

    def superseded(*args, **kwargs):
        if not replaced:
            replaced.append(True)
            with app.state.database.transaction() as db:
                db.execute("UPDATE reports SET lease_until=0 WHERE report_id=?", (report["report_id"],))
            assert jobs.process_one(worker)
            return b"bad stale result"
        return native(*args, **kwargs)

    monkeypatch.setattr(jobs, "run_bounded", superseded)
    assert worker.process_one()
    info = client.get(f"/v1/reports/{report['report_id']}", headers=authorization(receipt)).json()
    assert info["status"] == "READY"


def test_long_notes_stay_in_json_with_two_page_pdf(client, app):
    from services.worker.reporting.render import render_pdf

    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    assert worker.process_one()
    snapshot = client.get(f"/v1/reports/{report['report_id']}/json", headers=authorization(receipt)).json()
    snapshot["reviewer_note"] = "Requester viewpoint " + "review <script> text " * 90
    notes = [{"text": f"Note {i}: " + "\u754c" * 1900, "revision": 1} for i in range(50)]
    snapshot["case_context"] = {"title": "Long-notes layout QA", "notes": notes}
    snapshot["schema_version"] = "report-v5"
    snapshot["reader_policy"] = "compact-reader-v1"
    snapshot.pop("reader_document", None)
    raw = json.dumps(snapshot, ensure_ascii=False).encode()
    pdf = render_pdf(snapshot, hashlib.sha256(raw).hexdigest())
    reader = PdfReader(io.BytesIO(pdf))
    text = " ".join(p.extract_text() for p in reader.pages)
    assert len(reader.pages) == 2 and "Note excerpts shown" in text
    assert snapshot["case_context"]["notes"] == notes
    assert not any(p.get("/Annots") for p in reader.pages)


def test_compact_page_limit_is_enforced_inside_renderer(monkeypatch):
    from reportlab.pdfgen.canvas import Canvas

    from services.worker.reporting import render

    output = io.BytesIO()
    canvas = Canvas(output)
    for _ in range(3):
        canvas.drawString(20, 20, "unexpected page")
        canvas.showPage()
    canvas.save()
    monkeypatch.setattr(render, "build_pdf", lambda *a: output.getvalue())
    with pytest.raises(ValueError, match="REPORT_PAGE_LIMIT"):
        render.render_pdf({"reader_policy": "compact-reader-v1"}, "0" * 64)
