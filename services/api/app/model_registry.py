"""Qualification metadata is readable without importing the heavyweight ML runtime.

Verification results are cached in memory by file (mtime_ns, size) across the manifest,
receipt, adapter, and required model files so hot-path health/model polls never re-hash
files repeatedly while immediately invalidating if any artifact changes on disk.
"""

import hashlib
import json
import math
import os
import threading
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

_CACHE_LOCK = threading.Lock()
_QUALIFICATION_CACHE: dict[tuple, dict | None] = {}


def clear_qualification_cache() -> None:
    """Clear cached qualification state (useful for tests after swapping model files)."""
    with _CACHE_LOCK:
        _QUALIFICATION_CACHE.clear()


def _stat_sig(path: Path) -> tuple[int, int] | None:
    try:
        st = path.stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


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
    model_dir = settings.data_dir / "models" / folder_name
    receipt = model_dir / "qualification.json"
    manifest_sig = _stat_sig(manifest_path)
    receipt_sig = _stat_sig(receipt)
    file_sigs = tuple(_stat_sig(model_dir / filename) for filename in required_files)
    if manifest_sig is None or receipt_sig is None or any(sig is None for sig in file_sigs):
        return None
    try:
        pinned = json.loads(manifest_path.read_text(encoding="utf-8"))
        adapter = ROOT / pinned["adapter_path"]
        adapter_sig = _stat_sig(adapter)
        if adapter_sig is None:
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None

    cache_key = (str(model_dir), env_flag, manifest_sig, receipt_sig, adapter_sig, file_sigs)
    with _CACHE_LOCK:
        if cache_key in _QUALIFICATION_CACHE:
            return _QUALIFICATION_CACHE[cache_key]

    result: dict | None = None
    try:
        data = json.loads(receipt.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            difference = data.get("max_abs_logit_difference")
            if (
                type(difference) in (int, float)
                and math.isfinite(difference)
                and 0 <= difference <= 1e-5
                and data.get("manifest_sha256") == hashlib.sha256(manifest_path.read_bytes()).hexdigest()
                and data.get("status") == "PARITY_PASSED"
                and hashlib.sha256(adapter.read_bytes()).hexdigest() == pinned["adapter_sha256"]
            ):
                result = pinned
    except (OSError, ValueError, KeyError, TypeError, OverflowError):
        result = None

    with _CACHE_LOCK:
        _QUALIFICATION_CACHE[cache_key] = result
    return result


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
