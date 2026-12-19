"""Real SDK/custody integration. Declarations in fixtures are intentionally illustrative, not ground truth."""

import io
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from services.api.app.main import create_app
from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .forensic_fixtures import signed_jpeg
from .test_analysis import start
from .test_reports import queue


@pytest.mark.parametrize(
    "artifact,code", [("original", "CHECKSUM_MISMATCH"), ("preview", "PREVIEW_CHECKSUM_MISMATCH")]
)
def test_corrupt_download_never_serves_bytes_as_verified(app, client, artifact, code):
    receipt = upload(client).json()
    path = f"/v1/evidence/{receipt['evidence_id']}/" + ("content" if artifact == "original" else "preview")
    good = client.get(path, headers=authorization(receipt))
    assert good.status_code == 200
    assert (
        good.headers["X-Artifact-SHA256"] == receipt["sha256" if artifact == "original" else "preview_sha256"]
    )
    stored = (
        app.state.store.original(receipt["sha256"])
        if artifact == "original"
        else app.state.store.preview(receipt["evidence_id"])
    )
    stored.write_bytes(b"corrupted test bytes")
    bad = client.get(path, headers=authorization(receipt))
    assert bad.status_code == 409 and bad.json()["code"] == code
    assert bad.content != b"corrupted test bytes" and "X-Artifact-SHA256" not in bad.headers


@pytest.mark.parametrize(
    "source_type, verdict_code, heading",
    [
        ("computationalCapture", "CAMERA_CAPTURE_DECLARED", "Unclear"),
        ("trainedAlgorithmicMedia", "AI_GENERATION_DECLARED", "AI detected"),
    ],
)
def test_real_trusted_source_record_sets_consistent_assessment_and_report(
    app, tmp_path, source_type, verdict_code, heading
):
    content, root = signed_jpeg(source_type=source_type)
    anchors = tmp_path / "test-roots.pem"
    anchors.write_text(root)
    trusted_app = create_app(replace(app.state.settings, trust_anchors=anchors))
    with TestClient(trusted_app) as client:
        receipt = upload(client, content=content, media="image/jpeg").json()
        run = start(client, receipt)
        worker = Worker(trusted_app.state.settings, trusted_app.state.database, trusted_app.state.store)
        assert worker.process_one()
        result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
        decision = result["assessment"]["verdict"]
        assert decision["code"] == verdict_code
        assert decision["signer_trust"] == "TRUSTED_UNDER_POLICY"
        if source_type == "computationalCapture":
            assert "AI editing" in decision["explanation"]
        assert set(decision["finding_ids"]) <= {f["finding_id"] for f in result["findings"]}
        assert result["assessment"]["review"]["headline"] == decision["title"]
        assert result["assessment"]["origin_summary"]["title"] == heading
        report = queue(client, receipt, run)
        assert worker.process_one()
        response = client.get(f"/v1/reports/{report['report_id']}/document", headers=authorization(receipt))
        assert response.status_code == 200
        document = response.json()["document"]
        assert document["title"] == heading
        observation, = document["reading"]["observations"]
        assert observation["direction"] == ("challenge" if source_type == "computationalCapture" else "support")
        assert observation["evidence_keys"] == ["source-record"]
        assert observation["steps"][2]["value"] == "Trusted under policy"
        assert document["explanation"] == result["assessment"]["origin_summary"]["explanation"]
        pdf = client.get(f"/v1/reports/{report['report_id']}/pdf", headers=authorization(receipt))
        text = " ".join(PdfReader(io.BytesIO(pdf.content)).pages[0].extract_text().split())
        assert heading in text
        assert "The AI detector did not run on this image." in text
