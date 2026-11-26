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
CONTROLLED_RECIPE_ID = "jpeg420-webp60-resize75-control-v3"
LINEAGE_RECIPE_ID = "jpeg420-webp60-resize75-lineage-v4"
TIME_BUDGET_SECONDS = 45
MAX_DERIVATIVE_BYTES = 20 * 1024 * 1024


def file_sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def inspect_stability(
    path: Path,
    adapter,
    temporary_root: Path,
    baseline: dict,
    check_cancel,
    recipe_id=RECIPE_ID,
    *,
    expected_sha256=None,
) -> dict:
    if recipe_id not in (LEGACY_RECIPE_ID, RECIPE_ID, CONTROLLED_RECIPE_ID, LINEAGE_RECIPE_ID):
        raise ProcessFailure("STABILITY_RECIPE_UNSUPPORTED")
    controlled = recipe_id in (CONTROLLED_RECIPE_ID, LINEAGE_RECIPE_ID)
    subsampling = 0 if recipe_id == LEGACY_RECIPE_ID else 2
    started = time.perf_counter()
    deadline = started + TIME_BUDGET_SECONDS

    def check_budget():
        check_cancel()
        if time.perf_counter() >= deadline:
            raise ProcessFailure("DEEP_TIME_BUDGET_EXCEEDED")

    check_budget()
    digest = file_sha256(path)
    if expected_sha256 is not None and digest != expected_sha256:
        raise ProcessFailure("CHECKSUM_MISMATCH")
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

    def predict_view(name, view, image_format, options, parameters):
        check_budget()
        descriptor, filename = tempfile.mkstemp(dir=temporary_root, suffix=f".{image_format.lower()}")
        os.close(descriptor)
        derived = Path(filename)
        try:
            view.save(derived, format=image_format, **options)
            created_at = time.time()
            if derived.stat().st_size > MAX_DERIVATIVE_BYTES:
                raise ProcessFailure("DEEP_DERIVATIVE_BYTE_LIMIT")
            check_budget()
            prediction = (
                adapter.predict(derived, deadline=deadline) if controlled else adapter.predict(derived)
            )
            derivative_sha256 = file_sha256(derived)
            check_budget()
            return {
                **({"lineage": {
                    "artifact_id": hashlib.sha256(f"{digest}:{recipe_id}:{name}:{derivative_sha256}".encode()).hexdigest(),
                    "parent_sha256": digest,
                    "created_at": created_at,
                    "method_version": recipe_id,
                    "retention": "TEMPORARY_DERIVATIVE_REMOVED",
                    "coordinate_mapping": {
                        "space": "encoded_pixel_edges", "scale_x_to_original": rgb.width / view.width,
                        "scale_y_to_original": rgb.height / view.height, "offset_x": 0, "offset_y": 0,
                    },
                }} if recipe_id == LINEAGE_RECIPE_ID else {}),
                "transform_id": name,
                "derived_sha256": derivative_sha256,
                "parameters": {"width": view.width, "height": view.height, **parameters},
                **asdict(prediction),
                "raw_logit_delta": prediction.raw_logit - baseline["raw_logit"],
            }
        finally:
            derived.unlink(missing_ok=True)

    for name, quality, scale in (("jpeg_q90", 90, 1.0), ("jpeg_q70", 70, 1.0), ("resize75_jpeg90", 90, 0.75)):
        check_budget()
        view = (
            rgb
            if scale == 1
            else rgb.resize(
                (max(1, round(rgb.width * scale)), max(1, round(rgb.height * scale))),
                Image.Resampling.LANCZOS,
            )
        )
        rows.append(
            predict_view(
                name,
                view,
                "JPEG",
                {"quality": quality, "subsampling": subsampling, "optimize": False},
                {
                    "operation": "RGB conversion without EXIF transpose; optional resize then JPEG encode",
                    "scale": scale,
                    "jpeg_quality": quality,
                    "subsampling": "4:2:0" if subsampling == 2 else "4:4:4",
                    "resize_filter": "LANCZOS" if scale != 1 else None,
                },
            )
        )

    controls = []
    if controlled:
        # Reuse the exact resized RGB raster from the JPEG probe. PNG serialization
        # adds no lossy encoding, so comparing the pair isolates the JPEG step.
        for name, raster, image_format, options, parameters, reference in (
            (
                "resize75_png",
                view,
                "PNG",
                {"icc_profile": None, "exif": b""},
                {
                    "operation": "RGB conversion without EXIF transpose; resize then lossless PNG encode",
                    "scale": 0.75,
                    "resize_filter": "LANCZOS",
                },
                rows[-1],
            ),
            (
                "webp_q60",
                rgb,
                "WEBP",
                {"quality": 60, "lossless": False, "method": 4},
                {
                    "operation": "RGB conversion without EXIF transpose; lossy WebP encode",
                    "scale": 1.0,
                    "webp_quality": 60,
                    "webp_method": 4,
                },
                None,
            ),
        ):
            check_cancel()
            if time.perf_counter() >= deadline:
                controls.append(
                    {"transform_id": name, "status": "SKIPPED", "reason_code": "DEEP_TIME_BUDGET_EXCEEDED"}
                )
                continue
            try:
                observation = predict_view(name, raster, image_format, options, parameters)
            except ProcessFailure as exc:
                if exc.code in ("CANCELLED", "MODEL_IDENTITY_MISMATCH"):
                    raise
                check_cancel()
                controls.append({"transform_id": name, "status": "ERROR", "reason_code": exc.code})
            except OSError:
                check_cancel()
                controls.append(
                    {"transform_id": name, "status": "ERROR", "reason_code": "DEEP_DERIVATIVE_IO_FAILED"}
                )
            else:
                result = {**observation, "status": "COMPLETED"}
                if reference:
                    result["matched_jpeg_raw_logit_delta"] = reference["raw_logit"] - observation["raw_logit"]
                controls.append(result)

    check_cancel()
    if file_sha256(path) != digest:
        raise ProcessFailure("CHECKSUM_MISMATCH")
    result = {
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
    if controlled:
        result["controlled_tests"] = controls
    return result
