"""Live local HTTP case/report/benchmark QA with owned procedural fixtures; always clean up grants and keys."""

import hashlib
import io
import json
import secrets
import time
from pathlib import Path

import httpx
from PIL import Image

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.owners import create_owner


def main():
    output = Path("docs/implementation_reports/sample-private-workspace")
    output.mkdir(parents=True, exist_ok=True)
    database = Database(Settings().data_dir)
    info, key = create_owner(database, "Disposable local QA")
    headers = {"Authorization": "Bearer " + key}
    evidence_ids, case_id, dataset_id = [], None, None
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=30) as client:

        def request(method, path, **kwargs):
            response = client.request(method, path, headers=kwargs.pop("headers", headers), **kwargs)
            response.raise_for_status()
            return response

        def wait(path):
            for _ in range(120):
                result = request("GET", path).json()
                if result["status"] not in ("QUEUED", "RUNNING"):
                    return result
                time.sleep(0.5)
            raise RuntimeError("Local worker timeout")

        try:
            case = request(
                "POST",
                "/v1/cases",
                json={
                    "title": "Illustrative QA case",
                    "description": "Procedural fixtures; no origin accuracy evidence.",
                },
            ).json()
            case_id = case["case_id"]
            images = []
            for i in range(4):
                stream = io.BytesIO()
                Image.new("RGB", (96 + i, 80), (25 * i, 120, 180)).save(stream, format="PNG")
                token = secrets.token_urlsafe(32)
                receipt = request(
                    "POST",
                    "/v1/evidence",
                    content=stream.getvalue(),
                    headers={"Authorization": "Bearer " + token, "Content-Type": "image/png"},
                ).json()
                evidence_ids.append(receipt["evidence_id"])
                request(
                    "POST",
                    f"/v1/cases/{case_id}/evidence",
                    json={"evidence_id": receipt["evidence_id"], "access_token": token, "retain_days": 1},
                )
                images.append(
                    {
                        "image_id": str(i),
                        "sha256": receipt["sha256"],
                        "format": "PNG",
                        "source": "Self-created procedural QA",
                        "parent_id": str(i),
                        "label": None,
                        "role": "QA_FIXTURE",
                        "evidence_id": receipt["evidence_id"],
                    }
                )
            note = "Illustrative reviewer hypothesis: the flat background is expected from this procedural fixture. It is not evidence of AI generation."
            request("POST", f"/v1/cases/{case_id}/notes", json={"text": note, "evidence_id": evidence_ids[0]})
            analysis = request(
                "POST", "/v1/analyses", json={"evidence_id": evidence_ids[0], "mode": "deep"}
            ).json()
            analysis = wait("/v1/analyses/" + analysis["analysis_id"])
            assert analysis["status"] == "COMPLETED", analysis
            report = request(
                "POST",
                "/v1/reports",
                json={"analysis_id": analysis["analysis_id"], "case_id": case_id, "include_case_notes": True},
            ).json()
            report = wait("/v1/reports/" + report["report_id"])
            assert report["status"] == "READY", report
            hashes = {}
            for kind, name in (
                ("pdf", "report.pdf"),
                ("json", "report.json"),
                ("receipt", "receipt.json"),
                ("bundle", "reviewer-bundle.zip"),
            ):
                result = request("GET", f"/v1/reports/{report['report_id']}/{kind}")
                digest = hashlib.sha256(result.content).hexdigest()
                assert digest == result.headers["X-Artifact-SHA256"]
                (output / name).write_bytes(result.content)
                hashes[name] = digest
            dataset = request(
                "POST",
                "/v1/benchmarks/datasets",
                json={
                    "name": "Owned procedural runtime QA",
                    "task": "DEPLOYMENT_PERFORMANCE",
                    "source_url": "local:procedural-fixtures",
                    "license": "Self-created QA fixtures; no third-party source",
                    "rights": "DECLARED_PRIVATE_USE_ALLOWED",
                    "ancestry": "UNVERIFIED",
                    "exposure": "DEVELOPMENT_EXPOSED",
                    "retain_days": 1,
                    "images": images,
                },
            ).json()
            dataset_id = dataset["dataset_id"]
            assert dataset["preflight"]["status"] == "READY_DEVELOPMENT_ONLY"
            run = request("POST", "/v1/benchmarks/runs", json={"dataset_id": dataset_id}).json()
            run = wait("/v1/benchmarks/runs/" + run["run_id"])
            assert run["status"] == "COMPLETED", run
            assert len(run["predictions"]) == 4 and "auroc" not in run["metrics"]
            exported = request("GET", f"/v1/benchmarks/runs/{run['run_id']}/export")
            assert hashlib.sha256(exported.content).hexdigest() == exported.headers["X-Artifact-SHA256"]
            (output / "benchmark.json").write_bytes(exported.content)
            receipt = {
                "analysis_status": analysis["status"],
                "report_status": report["status"],
                "report_hashes": hashes,
                "benchmark_status": run["status"],
                "benchmark_metrics": run["metrics"],
                "scope": "Live loopback HTTP and real CPU inference on four self-created procedural images. No accuracy or representative performance claim.",
            }
        finally:
            if dataset_id:
                request("DELETE", "/v1/benchmarks/datasets/" + dataset_id)
            for identifier in evidence_ids:
                request("DELETE", "/v1/evidence/" + identifier)
            if case_id:
                request("DELETE", "/v1/cases/" + case_id)
            with database.transaction() as db:
                db.execute("UPDATE owner_keys SET revoked=1 WHERE owner_id=?", (info.owner_id,))
        receipt["cleanup"] = (
            "QA evidence, case, dataset and server-side reports removed; disposable owner key revoked. Generated sample artifacts retained."
        )
        (output / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
