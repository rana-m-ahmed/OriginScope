"""Dual-detector (Soko-786 + DINOv3-L LoRA) pairing, interpretation, report, benchmark and parity tests."""

import hashlib
import io
import json
import os
from pathlib import Path

import pytest
from pypdf import PdfReader

from services.api.app.interpretation import review
from services.api.app.origin_summary import summarize_origin
from services.api.app.report_document import build_document, snapshot_document
from services.api.app.verdict import POLICY_ID, verdict
from services.worker.benchmarks.metrics import calculate
from services.worker.pipeline import Worker
from services.worker.reporting.render import render_pdf

from .conftest import authorization, image_bytes, upload
from .test_analysis import start
from .test_benchmarks import attached
from .test_cases import account
from .test_interpretation import finding
from .test_reports import analyzed, queue
from .test_verdict import declaration
from .test_verdict_v2 import CAMERA_TAGS, stability, tags, traces


def primary(score, identifier="soko"):
    return finding("MODEL_ORIGIN_SIGNAL", {"sigmoid_score": score, "raw_logit": 0.0}, method="commfor-224", identifier=identifier)


def secondary(score, identifier="dinov3"):
    return finding("MODEL_ORIGIN_SIGNAL", {"sigmoid_score": score, "raw_logit": 0.0}, method="dinov3l-lora", identifier=identifier)


def test_dual_detector_verdict_pairing_rules():
    # Both elevated -> AI_GENERATION_LIKELY (RED), BOTH_ELEVATED, both finding IDs linked.
    both_high = verdict([primary(0.75), secondary(0.82), tags(CAMERA_TAGS)])
    assert both_high.policy_id == POLICY_ID
    assert both_high.code == "AI_GENERATION_LIKELY" and both_high.color == "RED"
    assert both_high.detector_band == "ELEVATED" and both_high.secondary_detector_band == "ELEVATED"
    assert both_high.detector_agreement == "BOTH_ELEVATED"
    assert set(both_high.finding_ids) == {"soko", "dinov3"}
    assert "R17" in both_high.reference_ids

    # Primary LOW + secondary STRONG -> AI_SIGNAL_REVIEW (AMBER), SECONDARY_ONLY (never hard auto-flag alone).
    sec_only = verdict([primary(0.10), secondary(0.92)])
    assert sec_only.code == "AI_SIGNAL_REVIEW" and sec_only.color == "AMBER"
    assert sec_only.detector_agreement == "SECONDARY_ONLY"
    assert set(sec_only.finding_ids) == {"soko", "dinov3"}

    # Primary WEAK + secondary STRONG (no camera EXIF) -> corroborated AI_GENERATION_LIKELY (RED).
    corroborated = verdict([primary(0.45), secondary(0.90)])
    assert corroborated.code == "AI_GENERATION_LIKELY" and corroborated.color == "RED"
    assert corroborated.detector_agreement == "SECONDARY_ONLY"

    # Primary STRONG + secondary LOW -> AI_GENERATION_LIKELY (RED), PRIMARY_ONLY.
    pri_only = verdict([primary(0.91), secondary(0.08)])
    assert pri_only.code == "AI_GENERATION_LIKELY" and pri_only.color == "RED"
    assert pri_only.detector_agreement == "PRIMARY_ONLY"

    # Both LOW -> INCONCLUSIVE (AMBER), BOTH_LOW, never proves camera capture.
    both_low = verdict([primary(0.05), secondary(0.03)])
    assert both_low.code == "INCONCLUSIVE" and both_low.color == "AMBER"
    assert both_low.detector_agreement == "BOTH_LOW"
    assert "does not prove camera capture" in both_low.explanation
    assert set(both_low.finding_ids) == {"soko", "dinov3"}

    # Trusted signed camera + secondary STRONG -> EVIDENCE_CONFLICT (AMBER).
    conflict = verdict([declaration("digitalCapture", identifier="cam"), primary(0.10), secondary(0.93)])
    assert conflict.code == "EVIDENCE_CONFLICT" and conflict.color == "AMBER"
    assert set(conflict.finding_ids) == {"cam", "soko", "dinov3"}

    # Signed AI generation declaration decides first; both scores recorded without overriding.
    declared = verdict([declaration("trainedAlgorithmicMedia"), primary(0.02), secondary(0.04)])
    assert declared.code == "AI_GENERATION_DECLARED"
    assert declared.detector_band == "LOW" and declared.secondary_detector_band == "LOW"
    assert declared.detector_agreement == "BOTH_LOW"

    # Generator traces + both detectors -> linked when responsive.
    traced = verdict([traces(1), primary(0.80), secondary(0.70)])
    assert traced.code == "AI_GENERATION_LIKELY"
    assert set(traced.finding_ids) == {"traces", "soko", "dinov3"}

    # Persistent primary stability + secondary low still corroborates primary elevated.
    persisted = verdict([primary(0.70), secondary(0.10), tags(CAMERA_TAGS), stability([0.7, 0.7, 0.7, 0.7])])
    assert persisted.code == "AI_GENERATION_LIKELY"

    # Origin summary reports paired detectors.
    summary = summarize_origin(
        [primary(0.1), secondary(0.1)],
        "COMPLETED",
        both_low.model_dump(),
        [{"name": "cf224", "status": "COMPLETED"}, {"name": "dinov3", "status": "COMPLETED"}],
    )
    assert summary.state == "UNSURE"
    assert set(summary.finding_ids) == {"soko", "dinov3"}


def test_interpretation_and_v9_brief_report_pair_both_detectors(client, app):
    _, _, _, snapshot = analyzed(client, app), None, None, None
    receipt, run, worker = analyzed(client, app)
    report = queue(client, receipt, run)
    assert worker.process_one()
    base = f"/v1/reports/{report['report_id']}"
    snapshot = client.get(base + "/json", headers=authorization(receipt)).json()
    analysis = snapshot["analysis"]

    for stage_name, method_id, score, logit in (
        ("cf224", "commfor-224", 0.78, 1.26),
        ("dinov3", "dinov3l-lora", 0.88, 1.99),
    ):
        stage = next(s for s in analysis["stages"] if s["name"] == stage_name)
        stage["status"] = "COMPLETED"
        stage["reason_code"] = None
        analysis["findings"].append(
            {
                "finding_id": f"00000000-0000-0000-0000-00000000{stage_name[:4]}",
                "analysis_id": analysis["analysis_id"],
                "evidence_id": analysis["evidence_id"],
                "channel": "statistical",
                "claim_type": "MODEL_ORIGIN_SIGNAL",
                "method_id": method_id,
                "method_version": "qa-rev",
                "input_original_sha256": analysis["original_sha256"],
                "method_configuration_sha256": analysis["findings"][0]["method_configuration_sha256"],
                "observed_at": analysis["findings"][0]["observed_at"],
                "summary": f"{method_id} QA score.",
                "value": {"raw_logit": logit, "sigmoid_score": score, "score_direction": "higher_is_synthetic"},
                "limitations": ["QA fixture."],
            }
        )
    analysis["assessment"]["verdict"] = verdict(analysis["findings"], "COMPLETED").model_dump()
    snapshot["review"] = review(analysis["findings"], analysis["stages"])
    assert not any(
        gap["method"] == "Independent second detector / own trained ViT"
        for gap in snapshot["review"]["coverage_gaps"]
    )
    panel_titles = [p["title"] for p in snapshot["review"]["panels"]]
    assert "Soko-786 statistical response" in panel_titles
    assert "DINOv3-L LoRA statistical response" in panel_titles

    snapshot["schema_version"] = "report-v13"
    snapshot["reader_policy"] = "investigation-reader-v9"
    doc = build_document(snapshot)
    snapshot["reader_document"] = doc.model_dump()
    assert snapshot_document(snapshot) == doc
    assert doc.detector_status == "Elevated AI response"
    assert doc.secondary_detector_status == "Strong AI response"
    keys = {e.evidence_key for e in doc.evidence}
    assert {"detector", "secondary-detector"} <= keys
    assert any(c.check_key == "dinov3" and c.status == "COMPLETED" for c in doc.checks)
    assert any(m.title == "Secondary detector (DINOv3-L LoRA)" for m in doc.measurements)

    raw = json.dumps(snapshot, ensure_ascii=False).encode()
    pdf = render_pdf(snapshot, hashlib.sha256(raw).hexdigest())
    reader = PdfReader(io.BytesIO(pdf))
    assert 2 <= len(reader.pages) <= 5
    text = " ".join(p.extract_text() for p in reader.pages)
    assert "Soko-786" in text
    assert "DINOv3-L LoRA" in text

    # Only the test fixture changes. The stored v9 report must still reconstruct.
    assert doc.reading is None
    snapshot.update(schema_version="report-v14", reader_policy="investigation-reader-v10")
    secondary = next(f for f in analysis["findings"] if f["method_id"] == "dinov3l-lora")
    secondary["value"].update(sigmoid_score=0.12, raw_logit=-1.99)
    analysis["assessment"]["verdict"] = verdict(analysis["findings"], "COMPLETED").model_dump()
    snapshot["review"] = review(analysis["findings"], analysis["stages"])
    visual = build_document(snapshot)
    snapshot["reader_document"] = visual.model_dump()
    assert snapshot_document(snapshot) == visual
    support, challenge = visual.reading.observations
    assert support.direction == "support" and support.responses == [0.78]
    assert challenge.direction == "challenge" and challenge.responses == [0.78, 0.12]
    assert challenge.evidence_keys == ["detector", "secondary-detector"]
    pdf = render_pdf(snapshot, "0" * 64)
    reader = PdfReader(io.BytesIO(pdf))
    text = " ".join(page.extract_text() for page in reader.pages)
    assert challenge.title in text and "0.1200" in text
    assert text.index("Evidence in favour") < text.index("Evidence against")
    snapshot["reader_document"]["reading"]["observations"][0]["responses"] = [0.99]
    with pytest.raises(ValueError, match="READER_DOCUMENT_MISMATCH"):
        snapshot_document(snapshot)


def test_benchmark_accepts_model_id_selection_and_fails_closed_when_unqualified(app, client):
    _, _, headers = account(app)
    body = attached(client)
    dataset = client.post("/v1/benchmarks/datasets", json=body, headers=headers).json()
    for model_id in ("soko-786", "dinov3l-lora"):
        resp = client.post(
            "/v1/benchmarks/runs",
            json={"dataset_id": dataset["dataset_id"], "model_id": model_id},
            headers=headers,
        )
        assert resp.status_code == 409 and resp.json()["code"] == "MODEL_NOT_QUALIFIED"


@pytest.mark.skipif(
    os.getenv("ORIGINSCOPE_TEST_REAL_ML") != "1",
    reason="Real ML is opt-in and requires qualified assets/runtime",
)
def test_real_dual_detectors_end_to_end_and_edge_cases(app, client, monkeypatch, tmp_path):
    dinov3_src = Path(".data/models/dinov3l-lora")
    cf_src = Path(".data/models/commfor-224")
    if not (dinov3_src / "qualification.json").is_file():
        pytest.skip("DINOv3-L LoRA qualification.json not present yet")

    monkeypatch.setenv("ORIGINSCOPE_ENABLE_CF224", "1")
    monkeypatch.setenv("ORIGINSCOPE_ENABLE_DINOV3", "1")

    cf_dst = app.state.settings.data_dir / "models" / "commfor-224"
    cf_dst.mkdir(parents=True)
    os.link(cf_src / "model.safetensors", cf_dst / "model.safetensors")
    (cf_dst / "qualification.json").write_bytes((cf_src / "qualification.json").read_bytes())

    d_dst = app.state.settings.data_dir / "models" / "dinov3l-lora"
    d_dst.mkdir(parents=True)
    os.link(dinov3_src / "backbone.safetensors", d_dst / "backbone.safetensors")
    os.link(dinov3_src / "adapter.safetensors", d_dst / "adapter.safetensors")
    (d_dst / "qualification.json").write_bytes((dinov3_src / "qualification.json").read_bytes())

    golden_cf = json.loads((cf_src / "qualification.json").read_text())["rows"][0]
    golden_d = json.loads((dinov3_src / "qualification.json").read_text())["rows"][0]

    # Run dual-model analysis on the DINOv3 golden fixture image
    image = (dinov3_src / "parity-fixtures" / golden_d["fixture"]).read_bytes()
    receipt = upload(client, image, media="image/jpeg").json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    try:
        assert worker.process_one()
        result = client.get(f"/v1/analyses/{run['analysis_id']}", headers=authorization(receipt)).json()
        cf_f = next(f for f in result["findings"] if f["method_id"] == "commfor-224")
        d_f = next(f for f in result["findings"] if f["method_id"] == "dinov3l-lora")
        assert abs(d_f["value"]["raw_logit"] - golden_d["reference_raw_logit"]) <= 1e-5
        assert 0.0 <= cf_f["value"]["sigmoid_score"] <= 1.0
        assert result["assessment"]["verdict"]["secondary_detector_score"] is not None
        assert result["assessment"]["verdict"]["detector_score"] is not None
        assert client.get("/v1/models").json()[1]["status"] == "QUALIFIED_LOCAL_ASSET"

        # Tiny 1x1 image still succeeds with reflect padding for DINOv3 while CF224 works too
        tiny_receipt = upload(client, image_bytes(size=(1, 1))).json()
        tiny_run = start(client, tiny_receipt, key="tiny-dual-key")
        assert worker.process_one()
        tiny_res = client.get(
            f"/v1/analyses/{tiny_run['analysis_id']}", headers=authorization(tiny_receipt)
        ).json()
        assert next(s for s in tiny_res["stages"] if s["name"] == "dinov3")["status"] == "COMPLETED"

        # Benchmark run targeting dinov3l-lora
        _, _, headers = account(app)
        body = attached(client)
        dataset = client.post("/v1/benchmarks/datasets", json=body, headers=headers).json()
        bench = client.post(
            "/v1/benchmarks/runs",
            json={"dataset_id": dataset["dataset_id"], "model_id": "dinov3l-lora"},
            headers=headers,
        )
        assert bench.status_code == 202, bench.text
        assert worker.process_one()
        bench_res = client.get(f"/v1/benchmarks/runs/{bench.json()['run_id']}", headers=headers).json()
        assert bench_res["status"] == "COMPLETED"
        assert bench_res["model_id"] == "dinov3l-lora"
        assert len(bench_res["predictions"]) == 4

        # Verify calculate accepts DINOv3 metrics cleanly
        calc = calculate(
            [
                {**p, "label": i % 2}
                for i, p in enumerate(bench_res["predictions"])
            ],
            "FULL_SYNTHETIC_ORIGIN_BINARY",
            0.5,
        )
        assert 0.0 <= calc["auroc"] <= 1.0
        assert golden_cf["reference_raw_logit"] is not None
    finally:
        if worker.cf224:
            worker.cf224.close()
        if worker.dinov3:
            worker.dinov3.close()
