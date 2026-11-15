"""Exercise the running local API with a generated signed QA raster; export a sample then delete the evidence."""

import argparse
import hashlib
import io
import json
import secrets
import time
from pathlib import Path

import httpx
from PIL import Image, ImageDraw

from services.api.tests.forensic_fixtures import signed_jpeg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("quick", "deep"), default="quick")
    parser.add_argument(
        "--visual-fixture",
        action="store_true",
        help="Use an owned detailed procedural display fixture; not a labeled accuracy example.",
    )
    parser.add_argument(
        "--output", type=Path, default=Path("docs/implementation_reports/sample-report-readable")
    )
    args = parser.parse_args()
    folder = args.output
    folder.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    headers = {"Authorization": "Bearer " + token}
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=30) as client:
        raster = None
        if args.visual_fixture:
            display = Image.new("RGB", (720, 480))
            pixels = display.load()
            for y in range(480):
                for x in range(720):
                    pixels[x, y] = (int(40 + x / 720 * 170), int(60 + y / 480 * 150), int(180 - x / 720 * 90))
            drawing = ImageDraw.Draw(display)
            drawing.polygon(
                [(0, 410), (220, 130), (370, 300), (500, 180), (720, 430), (720, 480), (0, 480)],
                fill=(25, 70, 80),
            )
            for x in range(200, 530, 7):
                drawing.line((x, 165, x, 350), fill=(240, 220, 165), width=2)
            drawing.ellipse((490, 30, 610, 150), fill=(252, 225, 130))
            drawing.text(
                (25, 25), "ILLUSTRATIVE PROCEDURAL QA / NOT A CAMERA OR AI ACCURACY EXAMPLE", fill="white"
            )
            encoded = io.BytesIO()
            display.save(encoded, format="JPEG", quality=95)
            raster = encoded.getvalue()
        image, _ = signed_jpeg(source_bytes=raster)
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
            report = client.post(
                "/v1/reports",
                json={
                    "analysis_id": run_id,
                    "reviewer_note": "Demonstration only: self-created procedural QA artwork with an illustrative signed AI-use declaration from an untrusted QA signer. It is not a real-world origin or accuracy example."
                    if args.visual_fixture
                    else "",
                },
                headers=headers,
            )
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
            verification = {
                "analysis_status": analysis["status"],
                "stages": analysis["stages"],
                "report": info,
                "source": "Generated QA raster; no independent accuracy claim",
            }
        finally:
            deleted = client.delete(f"/v1/evidence/{evidence['evidence_id']}", headers=headers)
            deleted.raise_for_status()
    print("Sample report artifacts saved; uploaded QA evidence deleted.")
    verification["cleanup"] = "Uploaded generated QA evidence and server-side reports deleted."
    (folder / "verification.json").write_text(json.dumps(verification, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(verification, indent=2))


if __name__ == "__main__":
    main()
