"""Qualification metadata is readable without importing the heavyweight ML runtime."""

import hashlib
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "ml" / "cf224-manifest.json"
INFERENCE_RUNTIME = {
    "policy_id": "resident-cf224-v1",
    "startup_timeout_seconds": 60,
    "request_timeout_seconds": 30,
    "max_response_bytes": 16384,
}


def qualification(settings) -> dict | None:
    if os.getenv("ORIGINSCOPE_ENABLE_CF224", "0") != "1":
        return None
    receipt = settings.data_dir / "models" / "commfor-224" / "qualification.json"
    try:
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None
        difference = data.get("max_abs_logit_difference")
        if (
            type(difference) not in (int, float)
            or not math.isfinite(difference)
            or not 0 <= difference <= 1e-5
        ):
            return None
        if data["manifest_sha256"] != hashlib.sha256(MANIFEST.read_bytes()).hexdigest():
            return None
        if data["status"] != "PARITY_PASSED":
            return None
        pinned = json.loads(MANIFEST.read_text(encoding="utf-8"))
        adapter = ROOT / pinned["adapter_path"]
        if hashlib.sha256(adapter.read_bytes()).hexdigest() != pinned["adapter_sha256"]:
            return None
        if not (settings.data_dir / "models" / "commfor-224" / "model.safetensors").is_file():
            return None
        return pinned
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        return None
