"""Isolated real-checkpoint/report QA on the retained, labeled campaign sources.

Run with .venv-ml Python. Raw files/reports/keys remain ignored under .data.
"""

import argparse
import hashlib
import io
import json
import os
import secrets
import time
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfReader

from scripts.verify_report_bundle import verify
from services.api.app.config import Settings
from services.api.app.main import create_app
from services.api.tests.forensic_fixtures import signed_jpeg
from services.worker.forensics.technical import inspect_technical
from services.worker.pipeline import Worker

ROOT = Path(".data/report-upgrade-20261116")
CAMPAIGN = Path(".data/rigorous-campaign-20261116")


def export():
    """Share measurements and byte receipts, never embedded images or capabilities."""
    output = json.loads((ROOT / "results.json").read_bytes())
    assert len(output["observations"]) == 20 and len(output["diagnostics"]) == 96
    assert output["failed"] == 0 and all(c["passed"] for c in output["checks"])
    target = Path("docs/implementation_reports/report-upgrade-20261116")
    target.mkdir(parents=True, exist_ok=True)
    (target / "results.json").write_text(json.dumps(output, indent=2), encoding="utf-8", newline="\n")
    failures = json.loads((ROOT / "initial-failures.json").read_bytes())
    (target / "initial-failures.json").write_text(
        json.dumps(failures, indent=2), encoding="utf-8", newline="\n"
    )
    receipts = {}
    for pdf in sorted((ROOT / "reports").glob("*/report.pdf")):
        receipts[pdf.parent.name] = {
            "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
            "size": pdf.stat().st_size,
            "pages": len(PdfReader(pdf).pages),
            "retention": "Image-bearing PDF retained under ignored local .data; not committed",
        }
    (target / "report-receipts.json").write_text(
        json.dumps(receipts, indent=2), encoding="utf-8", newline="\n"
    )
    hashes = {
        file.name: hashlib.sha256(file.read_bytes()).hexdigest()
        for file in target.iterdir()
        if file.is_file() and file.name != "artifact-hashes.json"
    }
    (target / "artifact-hashes.json").write_text(json.dumps(hashes, indent=2), encoding="utf-8", newline="\n")
    print(json.dumps({"exported": str(target), "checks_passed": output["passed"]}), flush=True)


def run():
    os.environ["ORIGINSCOPE_ENABLE_CF224"] = "1"
    ROOT.mkdir(parents=True, exist_ok=True)
    prepared = json.loads((CAMPAIGN / "prepared.json").read_bytes())
    models = ROOT / "models/commfor-224"
    models.mkdir(parents=True, exist_ok=True)
    if not (models / "model.safetensors").exists():
        os.link(Path(".data/models/commfor-224/model.safetensors"), models / "model.safetensors")
    (models / "qualification.json").write_bytes(
        Path(".data/models/commfor-224/qualification.json").read_bytes()
    )
    app = create_app(Settings(data_dir=ROOT.resolve()))
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    diagnostics = []
    # Repeated observations of 16 parents, not 96 independent accuracy examples.
    for row in prepared["rows"]:
        started = time.perf_counter()
        value = inspect_technical(Path(row["path"]))
        diagnostics.append(
            {
                "image_id": row["image_id"],
                "parent_id": row["parent_id"],
                "label": row["label"],
                "seconds": time.perf_counter() - started,
                "spatial": value["spatial_diagnostics"],
            }
        )
    selected = [
        {"id": source["id"], "bytes": Path(source["path"]).read_bytes(), "label": source["label"]}
        for source in prepared["sources"]
    ]
    for identifier in ("ai-astronaut__matched512_jpeg90", "camera-astronaut__matched512_jpeg70"):
        row = next(row for row in prepared["rows"] if row["image_id"] == identifier)
        selected.append({"id": identifier, "bytes": Path(row["path"]).read_bytes(), "label": row["label"]})
    camera = next(item["bytes"] for item in selected if item["id"] == "camera-astronaut")
    with Image.open(io.BytesIO(camera)) as image:
        stream = io.BytesIO()
        image.convert("RGB").save(stream, format="JPEG", quality=90)
    signed, _ = signed_jpeg(source_bytes=stream.getvalue())
    selected.append({"id": "false-signed-camera", "bytes": signed, "label": 0})
    stream = io.BytesIO()
    Image.new("RGB", (1, 1), (128, 128, 128)).save(stream, format="PNG")
    selected.append({"id": "tiny-transport-only", "bytes": stream.getvalue(), "label": None})
    results, checks = [], []
    try:
        with TestClient(app) as client:
            for item in selected:
                cap = secrets.token_urlsafe(32)
                headers = {"Authorization": "Bearer " + cap}
                with Image.open(io.BytesIO(item["bytes"])) as image:
                    media = "image/jpeg" if image.format == "JPEG" else "image/png"
                receipt = client.post(
                    "/v1/evidence", content=item["bytes"], headers={**headers, "Content-Type": media}
                )
                receipt.raise_for_status()
                identifier = receipt.json()["evidence_id"]
                try:
                    mode = "quick" if item["label"] is None else "deep"
                    run = client.post(
                        "/v1/analyses", json={"evidence_id": identifier, "mode": mode}, headers=headers
                    )
                    run.raise_for_status()
                    assert worker.process_one()
                    analysis = client.get("/v1/analyses/" + run.json()["analysis_id"], headers=headers).json()
                    checks.append(
                        {
                            "name": "analysis_completed:" + item["id"],
                            "passed": analysis["status"] == "COMPLETED",
                        }
                    )
                    technical = next(
                        f["value"]
                        for f in analysis["findings"]
                        if f["method_id"] == "bounded-raster-diagnostics"
                    )
                    model = next(
                        f["value"] for f in analysis["findings"] if f["claim_type"] == "MODEL_ORIGIN_SIGNAL"
                    )
                    deep = next(
                        (
                            f["value"]
                            for f in analysis["findings"]
                            if f["claim_type"] == "PROCESSING_SENSITIVITY"
                        ),
                        None,
                    )
                    if deep:
                        checks.append(
                            {
                                "name": "frozen_420_recipe:" + item["id"],
                                "passed": deep["recipe_id"] == "jpeg420-90-70-resize75-v2"
                                and all(r["parameters"]["subsampling"] == "4:2:0" for r in deep["rows"][1:]),
                            }
                        )
                    folder = ROOT / "reports" / item["id"]
                    folder.mkdir(parents=True, exist_ok=True)
                    (folder / "analysis.json").write_text(json.dumps(analysis, indent=2))
                    report = client.post(
                        "/v1/reports",
                        json={
                            "analysis_id": analysis["analysis_id"],
                            "reviewer_note": "QA source labels are separately documented and are not automatic origin findings.",
                        },
                        headers=headers,
                    )
                    report.raise_for_status()
                    assert worker.process_one()
                    base = "/v1/reports/" + report.json()["report_id"]
                    info = client.get(base, headers=headers).json()
                    assert info["status"] == "READY", info
                    for suffix in ("pdf", "json", "bundle"):
                        response = client.get(base + "/" + suffix, headers=headers)
                        response.raise_for_status()
                        name = "bundle.zip" if suffix == "bundle" else "report." + suffix
                        (folder / name).write_bytes(response.content)
                    checks.append(
                        {
                            "name": "bundle:" + item["id"],
                            "passed": verify(folder / "bundle.zip")["status"]
                            == "BYTE_AND_REFERENCE_CHECKS_PASSED",
                        }
                    )
                    pages = PdfReader(folder / "report.pdf").pages
                    texts = [" ".join(page.extract_text().split()) for page in pages]
                    text = " ".join(texts)
                    checks.append(
                        {
                            "name": "report_structure:" + item["id"],
                            "passed": "VERDICT:" in texts[0]
                            and "Declaration trust" in texts[0]
                            and "What do the pixel traces show?" in text
                            and cap not in text
                            and all(len(p) > 150 for p in texts)
                            and not any(page.get("/Annots") for page in pages),
                            "pages": len(pages),
                            "page_text_lengths": [len(p) for p in texts],
                        }
                    )
                    if item["id"] == "false-signed-camera":
                        checks.append(
                            {
                                "name": "untrusted_scope_on_cover",
                                "passed": "Signer NOT trusted" in texts[0]
                                and analysis["assessment"]["verdict"]["signer_trust"] == "UNTRUSTED",
                            }
                        )
                    original = client.get("/v1/evidence/" + identifier + "/content", headers=headers)
                    checks.append(
                        {
                            "name": "original_integrity:" + item["id"],
                            "passed": hashlib.sha256(original.content).digest()
                            == hashlib.sha256(item["bytes"]).digest(),
                        }
                    )
                    results.append(
                        {
                            "image_id": item["id"],
                            "label": item["label"],
                            "analysis_status": analysis["status"],
                            "verdict": analysis["assessment"]["verdict"],
                            "model": model,
                            "deep": deep,
                            "spatial_status": technical["spatial_diagnostics"]["status"],
                            "pages": len(pages),
                        }
                    )
                    print(
                        json.dumps(
                            {"image": item["id"], "status": analysis["status"], "report_pages": len(pages)}
                        ),
                        flush=True,
                    )
                finally:
                    deletion = client.delete("/v1/evidence/" + identifier, headers=headers)
                    checks.append(
                        {"name": "isolated_cleanup:" + item["id"], "passed": deletion.status_code == 204}
                    )
    finally:
        if worker.cf224:
            worker.cf224.close()
    output = {
        "scope": "Engineering/report QA on retained development samples, not new independent detector accuracy evidence. No threshold tuning or training.",
        "diagnostics": diagnostics,
        "observations": results,
        "checks": checks,
        "passed": sum(c["passed"] for c in checks),
        "failed": sum(not c["passed"] for c in checks),
    }
    (ROOT / "results.json").write_text(json.dumps(output, indent=2))
    print(json.dumps({"passed": output["passed"], "failed": output["failed"]}), flush=True)
    assert output["failed"] == 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export-existing", action="store_true")
    if parser.parse_args().export_existing:
        export()
    else:
        run()
