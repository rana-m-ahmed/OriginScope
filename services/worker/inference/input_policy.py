"""Bound native resize allocation before entering the pinned numerical adapter."""

import warnings

from PIL import Image

from services.worker.processes import ProcessFailure

RESIZED_PIXEL_BUDGET = 8_000_000


def validate_input(path):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as image:
                width, height = image.size
                if width * height > 30_000_000 or max(width, height) > 16000:
                    raise ProcessFailure("MODEL_INPUT_PIXEL_LIMIT")
                # Native torchvision Resize(256) preserves aspect ratio. Very thin
                # otherwise-small images can allocate gigabytes before CenterCrop.
                resized_long = int(256 * max(width, height) / min(width, height))
                if 256 * resized_long > RESIZED_PIXEL_BUDGET:
                    raise ProcessFailure("MODEL_RESIZE_BUDGET_EXCEEDED")
    except (OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ProcessFailure("MODEL_INPUT_INVALID") from exc


def validate_native_crop_input(path):
    """Bound decoded raster dimensions for native-resolution 256 px crop detectors (no resize)."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as image:
                width, height = image.size
                if width <= 0 or height <= 0:
                    raise ProcessFailure("MODEL_INPUT_INVALID")
                if width * height > 30_000_000 or max(width, height) > 16000:
                    raise ProcessFailure("MODEL_INPUT_PIXEL_LIMIT")
                # Reflect-padding a 1D extreme aspect ratio to 256 px stays bounded.
                if max(width, 256) * max(height, 256) > 30_000_000 + 256 * 16000:
                    raise ProcessFailure("MODEL_INPUT_PIXEL_LIMIT")
    except (OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ProcessFailure("MODEL_INPUT_INVALID") from exc
