"""Exercise the running local API with a generated signed QA raster; export a sample then delete the evidence."""

import argparse
import hashlib
import json
import secrets
import time
from pathlib import Path

import httpx

from services.api.tests.forensic_fixtures import signed_jpeg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("quick", "deep"), default="quick")
    parser.add_argument(
        "--output", type=Path, default=Path("docs/implementation_reports/sample-report-readable")
    )
    args = parser.parse_args()
    folder = args.output
    folder.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    headers = {"Authorization": "Bearer " + token}
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=30) as client:
        image, _ = signed_jpeg()
        accepted = client.post(
            "/v1/evidence", content=image, headers={**headers, "Content-Type": "image/jpeg"}
        )
        accepted.raise_for_status()
        evidence = accepted.json()
        assert evidence["sha256"] == hashlib.sha256(image).hexdigest()
        try:
            run = client.post(
                "/v1/analyses",
                json={"evidence_id": evidence["evidence_id"], "mode": args.mode},
                headers=headers,
            )
            run.raise_for_status()
            run_id = run.json()["analysis_id"]
            for _ in range(120):
                response = client.get(f"/v1/analyses/{run_id}", headers=headers)
                response.raise_for_status()
                analysis = response.json()
                if analysis["status"] not in ("QUEUED", "RUNNING"):
                    break
                time.sleep(1)
            else:
                raise RuntimeError("Worker did not complete the analysis within the smoke budget")
            provenance = next(f for f in analysis["findings"] if f["method_id"] == "c2pa-reader")
            assert provenance["value"]["validation"] == "VALID"
            assert provenance["value"]["trust"] == "UNTRUSTED"
            report = client.post("/v1/reports", json={"analysis_id": run_id}, headers=headers)
            report.raise_for_status()
            report_id = report.json()["report_id"]
            for _ in range(45):
                response = client.get(f"/v1/reports/{report_id}", headers=headers)
                response.raise_for_status()
                info = response.json()
                if info["status"] in ("READY", "ERROR"):
                    break
                time.sleep(1)
            assert info["status"] == "READY", info
            for kind, name in (
                ("pdf", "report.pdf"),
                ("json", "report.json"),
                ("receipt", "receipt.json"),
                ("bundle", "reviewer-bundle.zip"),
            ):
                result = client.get(f"/v1/reports/{report_id}/{kind}", headers=headers)
                result.raise_for_status()
                assert hashlib.sha256(result.content).hexdigest() == result.headers["x-artifact-sha256"]
                (folder / name).write_bytes(result.content)
            print(
                json.dumps(
                    {
                        "analysis_status": analysis["status"],
                        "stages": analysis["stages"],
                        "report": info,
                        "source": "Generated QA raster; no independent accuracy claim",
                    },
                    indent=2,
                )
            )
        finally:
            deleted = client.delete(f"/v1/evidence/{evidence['evidence_id']}", headers=headers)
            deleted.raise_for_status()
    print("Sample report artifacts saved; uploaded QA evidence deleted.")


if __name__ == "__main__":
    main()
