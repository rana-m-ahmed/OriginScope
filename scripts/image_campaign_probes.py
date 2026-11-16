"""Adversarial live API checks on controlled real/generated content, with separate disposable ownership."""

import hashlib
import io
import json
import secrets
import struct
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
from PIL import Image, PngImagePlugin

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.owners import create_owner
from services.api.tests.forensic_fixtures import signed_jpeg, tamper_jpeg_quantization

ROOT = Path(".data/rigorous-campaign-20261116")
PREFIX = "http://cv.iptc.org/newscodes/digitalsourcetype/"


def run():
    database = Database(Settings().data_dir)
    owner, token = create_owner(database, "Disposable adversarial image probes")
    outsider, outside_token = create_owner(database, "Disposable probe outsider")
    headers = {"Authorization": "Bearer " + token}
    checks, evidence, datasets, observations = [], [], [], []
    case_id = None
    prepared = json.loads((ROOT / "prepared.json").read_bytes())
    camera = Path(next(s["path"] for s in prepared["sources"] if s["id"] == "camera-astronaut")).read_bytes()
    ai = Path(next(s["path"] for s in prepared["sources"] if s["id"] == "ai-astronaut")).read_bytes()

    def check(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=45) as client:

        def request(method, path, **kwargs):
            response = client.request(method, path, headers=kwargs.pop("headers", headers), **kwargs)
            response.raise_for_status()
            return response

        def upload(data, media="image/png", key=None, cap=None):
            cap = cap or secrets.token_urlsafe(32)
            receipt = request(
                "POST",
                "/v1/evidence",
                content=data,
                headers={
                    "Authorization": "Bearer " + cap,
                    "Content-Type": media,
                    "Idempotency-Key": key or secrets.token_hex(16),
                },
            ).json()
            evidence.append(receipt)
            return receipt

        def analyze(data, identifier, media="image/png", expected=None):
            receipt = upload(data, media)
            request(
                "POST",
                f"/v1/cases/{case_id}/evidence",
                json={
                    "evidence_id": receipt["evidence_id"],
                    "access_token": receipt["access_token"],
                    "retain_days": 1,
                },
            )
            run_info = request("POST", "/v1/analyses", json={"evidence_id": receipt["evidence_id"]}).json()
            deadline = time.monotonic() + 120
            while True:
                result = request("GET", "/v1/analyses/" + run_info["analysis_id"]).json()
                if result["status"] not in ("QUEUED", "RUNNING"):
                    break
                if time.monotonic() > deadline:
                    raise RuntimeError("Probe analysis timeout")
                time.sleep(0.3)
            decision = result["assessment"]["verdict"]
            check(
                identifier,
                result["status"] == "COMPLETED" and (not expected or decision["code"] == expected),
                {"status": result["status"], "verdict": decision["code"], "expected": expected},
            )
            observations.append(
                {"id": identifier, "sha256": hashlib.sha256(data).hexdigest(), "analysis": result}
            )
            return receipt, result

        def tagged(data, term):
            with Image.open(io.BytesIO(data)) as original:
                rgb = original.convert("RGB")
            metadata = PngImagePlugin.PngInfo()
            metadata.add_itxt(
                "XML:com.adobe.xmp",
                '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description xmlns:dc="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" dc:DigitalSourceType="'
                + PREFIX
                + term
                + '"/></rdf:RDF></x:xmpmeta>',
            )
            output = io.BytesIO()
            rgb.save(output, format="PNG", pnginfo=metadata)
            return output.getvalue()

        try:
            case_id = request("POST", "/v1/cases", json={"title": "Adversarial declaration probes"}).json()[
                "case_id"
            ]
            invalid = [
                ("malformed_bytes", b"this is not a raster", "image/png", {422}),
                ("truncated_png", camera[:60], "image/png", {422}),
                (
                    "svg_not_accepted",
                    b'<svg xmlns="http://www.w3.org/2000/svg"><image href="http://127.0.0.1:9/private"/></svg>',
                    "image/svg+xml",
                    {415},
                ),
                ("byte_limit", b"x" * (20 * 1024 * 1024 + 1), "application/octet-stream", {413}),
            ]
            small = io.BytesIO()
            Image.new("RGB", (8, 8), "navy").save(small, format="PNG")
            original = small.getvalue()
            dimensions = struct.pack(">II", 6000, 6000) + original[24:29]
            bomb = (
                original[:16]
                + dimensions
                + struct.pack(">I", zlib.crc32(b"IHDR" + dimensions) & 0xFFFFFFFF)
                + original[33:]
            )
            invalid.append(("oversized_declared_pixels", bomb, "image/png", {413, 422}))
            animation = io.BytesIO()
            Image.new("RGB", (8, 8), "red").save(
                animation,
                format="WEBP",
                save_all=True,
                append_images=[Image.new("RGB", (8, 8), "blue")],
                duration=100,
                loop=0,
            )
            invalid.append(("animated_webp", animation.getvalue(), "image/webp", {422}))
            for name, data, media, accepted in invalid:
                response = client.post(
                    "/v1/evidence",
                    content=data,
                    headers={"Content-Type": media, "Authorization": "Bearer " + secrets.token_urlsafe(32)},
                )
                check(
                    name,
                    response.status_code in accepted,
                    {"status": response.status_code, "problem": response.json().get("code")},
                )
            cap, retry_key = secrets.token_urlsafe(32), secrets.token_hex(16)
            with ThreadPoolExecutor(max_workers=8) as pool:
                repeated = list(pool.map(lambda _: upload(camera, key=retry_key, cap=cap), range(8)))
            check(
                "concurrent_idempotent_upload",
                len({r["evidence_id"] for r in repeated}) == 1,
                {"requests": 8, "logical_ids": len({r["evidence_id"] for r in repeated})},
            )
            shared = repeated[0]
            path = "/v1/evidence/" + shared["evidence_id"]
            check("missing_capability_denied", client.get(path).status_code == 401, "Missing bearer refused.")
            check(
                "other_owner_denied",
                client.get(path, headers={"Authorization": "Bearer " + outside_token}).status_code == 404,
                "A valid unrelated owner cannot read an ungranted image.",
            )
            conflict = client.post(
                "/v1/evidence",
                content=ai,
                headers={
                    "Content-Type": "image/png",
                    "Authorization": "Bearer " + cap,
                    "Idempotency-Key": retry_key,
                },
            )
            check(
                "upload_retry_payload_conflict", conflict.status_code == 409, {"status": conflict.status_code}
            )
            receipt_ai, _ = analyze(
                tagged(ai, "digitalCapture"), "generated_image_forged_camera_tag", expected="INCONCLUSIVE"
            )
            _, false_ai = analyze(
                tagged(camera, "trainedAlgorithmicMedia"),
                "camera_image_forged_ai_tag",
                expected="AI_USE_UNVERIFIED",
            )
            check(
                "editable_claim_is_not_signed_evidence",
                false_ai["assessment"]["verdict"]["signer_trust"] == "UNASSESSED",
                "Copied editable declaration remains unverified.",
            )
            raw = io.BytesIO()
            with Image.open(io.BytesIO(camera)) as image:
                image.convert("RGB").save(raw, format="JPEG", quality=90)
            signed, _ = signed_jpeg(source_bytes=raw.getvalue())
            _signed_receipt, signed_result = analyze(
                signed, "camera_photo_false_untrusted_signed_ai_claim", "image/jpeg", "AI_GENERATION_DECLARED"
            )
            check(
                "signed_false_claim_stays_untrusted",
                signed_result["assessment"]["verdict"]["signer_trust"] == "UNTRUSTED",
                "Valid signature authenticates a declaration, not camera/AI ground truth.",
            )
            analyze(
                tamper_jpeg_quantization(signed),
                "tampered_signed_claim_cannot_decide_origin",
                "image/jpeg",
                "INCONCLUSIVE",
            )
            body = {
                "name": "Blocked adversarial manifest",
                "task": "FULL_SYNTHETIC_ORIGIN_BINARY",
                "source_url": "local:probe",
                "license": "Controlled local test assets",
                "rights": "DECLARED_PRIVATE_USE_ALLOWED",
                "retain_days": 1,
                "images": [
                    {
                        "image_id": "camera",
                        "sha256": hashlib.sha256(camera).hexdigest(),
                        "format": "PNG",
                        "source": "camera",
                        "parent_id": "parent",
                        "label": 0,
                        "role": "DEVELOPMENT",
                    },
                    {
                        "image_id": "ai",
                        "sha256": hashlib.sha256(ai).hexdigest(),
                        "format": "PNG",
                        "source": "ai",
                        "parent_id": "other",
                        "label": 1,
                        "role": "DEVELOPMENT",
                    },
                ],
            }
            mutations = [
                ("rights_gate", {**body, "rights": "UNKNOWN"}, "RIGHTS_NOT_ADMITTED"),
                (
                    "conflicting_duplicate_labels",
                    {
                        **body,
                        "images": [
                            body["images"][0],
                            {**body["images"][1], "sha256": body["images"][0]["sha256"]},
                        ],
                    },
                    "CONFLICTING_DUPLICATE_LABELS",
                ),
                (
                    "declared_parent_role_leakage",
                    {
                        **body,
                        "images": [
                            body["images"][0],
                            {**body["images"][1], "parent_id": "parent", "role": "CALIBRATION"},
                        ],
                    },
                    "CROSS_ROLE_LEAKAGE",
                ),
                (
                    "codec_class_confound",
                    {**body, "images": [body["images"][0], {**body["images"][1], "format": "JPEG"}]},
                    "FORMAT_LABEL_CONFOUNDED",
                ),
            ]
            for name, manifest, expected in mutations:
                registered = request("POST", "/v1/benchmarks/datasets", json=manifest).json()
                datasets.append(registered["dataset_id"])
                check(
                    name,
                    registered["preflight"]["status"] == "BLOCKED"
                    and expected in {i["code"] for i in registered["preflight"]["issues"]},
                    registered["preflight"]["status"],
                )
                response = client.post(
                    "/v1/benchmarks/runs", json={"dataset_id": registered["dataset_id"]}, headers=headers
                )
                check(name + "_cannot_execute", response.status_code == 409, response.json().get("code"))
            run_info = request(
                "POST", "/v1/analyses", json={"evidence_id": receipt_ai["evidence_id"], "mode": "deep"}
            ).json()
            response = request("POST", f"/v1/analyses/{run_info['analysis_id']}/cancel").json()
            deadline = time.monotonic() + 60
            while response["status"] in ("QUEUED", "RUNNING") and time.monotonic() < deadline:
                time.sleep(0.2)
                response = request("GET", "/v1/analyses/" + run_info["analysis_id"]).json()
            check("cooperative_analysis_cancel", response["status"] == "CANCELLED", response["status"])
            private_report = request(
                "POST",
                "/v1/reports",
                json={
                    "analysis_id": signed_result["analysis_id"],
                    "case_id": case_id,
                    "reviewer_note": "Adversarial test: this documented camera photograph was deliberately given a false signed AI declaration by an untrusted QA signer. The declaration is not ground truth.",
                },
            ).json()
            report_id = private_report["report_id"]
            deadline = time.monotonic() + 120
            while private_report["status"] in ("QUEUED", "RUNNING") and time.monotonic() < deadline:
                time.sleep(0.3)
                private_report = request("GET", "/v1/reports/" + report_id).json()
            if private_report["status"] == "READY":
                folder = ROOT / "reports" / "adversarial-signed-camera"
                folder.mkdir(exist_ok=True)
                (folder / "report.pdf").write_bytes(request("GET", f"/v1/reports/{report_id}/pdf").content)
            check(
                "adversarial_report_completed", private_report["status"] == "READY", private_report["status"]
            )
            with database.transaction() as db:
                db.execute("UPDATE owner_keys SET revoked=1 WHERE owner_id=?", (outsider.owner_id,))
            check(
                "revoked_owner_key_refused",
                client.get("/v1/cases", headers={"Authorization": "Bearer " + outside_token}).status_code
                == 401,
                "Revoked workspace key is not accepted.",
            )
        finally:
            for dataset in datasets:
                request("DELETE", "/v1/benchmarks/datasets/" + dataset)
            for receipt in {r["evidence_id"]: r for r in evidence}.values():
                response = client.delete(
                    "/v1/evidence/" + receipt["evidence_id"],
                    headers={"Authorization": "Bearer " + receipt["access_token"]},
                )
                check(
                    "probe_delete:" + receipt["evidence_id"],
                    response.status_code in (204, 404),
                    response.status_code,
                )
            if case_id:
                request("DELETE", "/v1/cases/" + case_id)
            with database.transaction() as db:
                db.execute(
                    "UPDATE owner_keys SET revoked=1 WHERE owner_id IN (?,?)",
                    (owner.owner_id, outsider.owner_id),
                )
    result = {
        "checks": checks,
        "observations": observations,
        "software_passed": sum(c["passed"] for c in checks),
        "software_failed": sum(not c["passed"] for c in checks),
        "semantic_risk": "A camera photograph can be given a valid but false signed AI declaration. The app accurately reports the declaration and untrusted signer; that must not be sold as ground-truth AI detection.",
        "cleanup": "Probe evidence/cases/datasets deleted; disposable keys revoked.",
    }
    (ROOT / "adversarial-results.json").write_text(json.dumps(result, indent=2))
    print(
        json.dumps({k: result[k] for k in ("software_passed", "software_failed", "semantic_risk")}),
        flush=True,
    )
    assert result["software_failed"] == 0, "Adversarial checks failed; see adversarial-results.json"


if __name__ == "__main__":
    run()
