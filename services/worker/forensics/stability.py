"""Opt-in bounded same-image processing diagnostics, not independent authenticity votes."""

import hashlib
import os
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from PIL import Image

from services.worker.processes import ProcessFailure

RECIPE_ID = "jpeg420-90-70-resize75-v2"
LEGACY_RECIPE_ID = "jpeg90-jpeg70-resize75-v1"


def inspect_stability(
    path: Path, adapter, temporary_root: Path, baseline: dict, check_cancel, recipe_id=RECIPE_ID
) -> dict:
    if recipe_id not in (RECIPE_ID, LEGACY_RECIPE_ID):
        raise ProcessFailure("STABILITY_RECIPE_UNSUPPORTED")
    subsampling = 2 if recipe_id == RECIPE_ID else 0
    started = time.perf_counter()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    with Image.open(path) as image:
        if image.width * image.height > 8_000_000:
            raise ProcessFailure("DEEP_PIXEL_BUDGET_EXCEEDED")
        rgb = image.convert("RGB")
    rows = [
        {
            "transform_id": "original",
            "derived_sha256": digest,
            "parameters": {"operation": "unchanged original"},
            "raw_logit": baseline["raw_logit"],
            "sigmoid_score": baseline["sigmoid_score"],
            "raw_logit_delta": 0.0,
        }
    ]
    recipes = [("jpeg_q90", 90, 1.0), ("jpeg_q70", 70, 1.0), ("resize75_jpeg90", 90, 0.75)]
    for name, quality, scale in recipes:
        check_cancel()
        if time.perf_counter() - started > 45:
            raise ProcessFailure("DEEP_TIME_BUDGET_EXCEEDED")
        descriptor, filename = tempfile.mkstemp(dir=temporary_root, suffix=".jpg")
        os.close(descriptor)
        derived = Path(filename)
        try:
            view = (
                rgb
                if scale == 1
                else rgb.resize(
                    (max(1, round(rgb.width * scale)), max(1, round(rgb.height * scale))),
                    Image.Resampling.LANCZOS,
                )
            )
            view.save(derived, format="JPEG", quality=quality, subsampling=subsampling, optimize=False)
            if derived.stat().st_size > 20 * 1024 * 1024:
                raise ProcessFailure("DEEP_DERIVATIVE_BYTE_LIMIT")
            result = asdict(adapter.predict(derived))
            check_cancel()
            if time.perf_counter() - started > 45:
                raise ProcessFailure("DEEP_TIME_BUDGET_EXCEEDED")
            rows.append(
                {
                    "transform_id": name,
                    "derived_sha256": hashlib.sha256(derived.read_bytes()).hexdigest(),
                    "parameters": {
                        "operation": "RGB conversion without EXIF transpose; optional resize then JPEG encode",
                        "width": view.width,
                        "height": view.height,
                        "scale": scale,
                        "jpeg_quality": quality,
                        "subsampling": "4:2:0" if subsampling == 2 else "4:4:4",
                        "resize_filter": "LANCZOS" if scale != 1 else None,
                    },
                    **result,
                    "raw_logit_delta": result["raw_logit"] - baseline["raw_logit"],
                }
            )
        finally:
            derived.unlink(missing_ok=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ProcessFailure("CHECKSUM_MISMATCH")
    return {
        "recipe_id": recipe_id,
        "parent_sha256": digest,
        "unique_source_images": 1,
        "repeated_views": len(rows),
        "model": asdict(adapter.describe()),
        "threshold_policy": None,
        "rows": rows,
        "max_absolute_raw_logit_delta": max(abs(row["raw_logit_delta"]) for row in rows),
        "elapsed_seconds": time.perf_counter() - started,
        "interpretation": "Response stability only; no tampering or origin classification. Repeated views are not independent samples.",
    }
