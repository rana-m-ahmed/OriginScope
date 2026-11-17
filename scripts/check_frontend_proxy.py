"""Exercise the frontend's same-origin upload proxy above its default 10 MiB buffer."""

import hashlib
import io
import json
import random
import secrets
from pathlib import Path

import httpx
from PIL import Image


def run():
    image = Image.frombytes("RGB", (2048, 2048), random.Random(1729).randbytes(2048 * 2048 * 3))
    encoded = io.BytesIO()
    image.save(encoded, format="PNG", compress_level=0)
    content = encoded.getvalue()
    assert 10 * 1024 * 1024 < len(content) < 20 * 1024 * 1024
    headers = {"Authorization": "Bearer " + secrets.token_urlsafe(32)}
    receipt = None
    checks = []
    with httpx.Client(base_url="http://127.0.0.1:3000/api", timeout=60) as client:
        try:
            response = client.post(
                "/v1/evidence",
                content=content,
                headers={**headers, "Content-Type": "image/png", "Idempotency-Key": secrets.token_hex(16)},
            )
            response.raise_for_status()
            receipt = response.json()
            digest = hashlib.sha256(content).hexdigest()
            checks.append(
                {
                    "name": "large_valid_upload",
                    "passed": receipt["size"] == len(content) and receipt["sha256"] == digest,
                    "bytes": len(content),
                }
            )
            response = client.get("/v1/evidence/" + receipt["evidence_id"] + "/content", headers=headers)
            response.raise_for_status()
            checks.append(
                {
                    "name": "proxied_original_integrity",
                    "passed": hashlib.sha256(response.content).hexdigest()
                    == digest
                    == response.headers["X-Artifact-SHA256"],
                }
            )
            oversized = client.post(
                "/v1/evidence",
                content=b"x" * (20 * 1024 * 1024 + 1),
                headers={**headers, "Content-Type": "image/png"},
            )
            checks.append({"name": "oversized_input_refused", "passed": oversized.status_code == 413})
        finally:
            if receipt:
                deleted = client.delete("/v1/evidence/" + receipt["evidence_id"], headers=headers)
                checks.append({"name": "probe_deleted", "passed": deleted.status_code == 204})
    folder = Path(".data/frontend-experience")
    folder.mkdir(exist_ok=True)
    result = {
        "scope": "Transport/decoder fixture only. No origin label or detector accuracy claim.",
        "checks": checks,
    }
    (folder / "proxy-verification.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result))
    assert all(check["passed"] for check in checks)


if __name__ == "__main__":
    run()
