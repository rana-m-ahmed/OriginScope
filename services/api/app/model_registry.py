"""Qualification metadata is readable without importing the heavyweight ML runtime."""

import hashlib
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "ml" / "cf224-manifest.json"
DINOV3_MANIFEST = ROOT / "ml" / "dinov3l-manifest.json"
INFERENCE_RUNTIME = {
    "policy_id": "resident-cf224-v1",
    "startup_timeout_seconds": 60,
    "request_timeout_seconds": 30,
    "max_response_bytes": 16384,
}
DINOV3_RUNTIME = {
    "policy_id": "resident-dinov3l-lora-v1",
    "startup_timeout_seconds": 90,
    "request_timeout_seconds": 60,
    "max_response_bytes": 16384,
}


def _verified_qualification(
    settings,
    *,
    env_flag: str,
    folder_name: str,
    manifest_path: Path,
    required_files: tuple[str, ...],
) -> dict | None:
    if os.getenv(env_flag, "0") != "1":
        return None
    if not manifest_path.is_file():
        return None
    receipt = settings.data_dir / "models" / folder_name / "qualification.json"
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
        if data["manifest_sha256"] != hashlib.sha256(manifest_path.read_bytes()).hexdigest():
            return None
        if data["status"] != "PARITY_PASSED":
            return None
        pinned = json.loads(manifest_path.read_text(encoding="utf-8"))
        adapter = ROOT / pinned["adapter_path"]
        if hashlib.sha256(adapter.read_bytes()).hexdigest() != pinned["adapter_sha256"]:
            return None
        model_dir = settings.data_dir / "models" / folder_name
        if not all((model_dir / filename).is_file() for filename in required_files):
            return None
        return pinned
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        return None


def qualification(settings) -> dict | None:
    return _verified_qualification(
        settings,
        env_flag="ORIGINSCOPE_ENABLE_CF224",
        folder_name="commfor-224",
        manifest_path=MANIFEST,
        required_files=("model.safetensors",),
    )


def dinov3_qualification(settings) -> dict | None:
    return _verified_qualification(
        settings,
        env_flag="ORIGINSCOPE_ENABLE_DINOV3",
        folder_name="dinov3l-lora",
        manifest_path=DINOV3_MANIFEST,
        required_files=("backbone.safetensors", "adapter.safetensors"),
    )
