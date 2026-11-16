"""Original-raster processing diagnostics, not an AI detector or camera fingerprint.

Independent bounded recipes, implemented here without third-party forensic model code.
"""

import io
import math

from PIL import Image, ImageChops, ImageStat

RECIPE = {
    "id": "native-pixel-context-v1",
    "max_edge": 256,
    "region": "center crop, origin rounded down to an encoded 8-pixel boundary; no resizing",
    "orientation": "encoded raster; may differ from display preview",
    "residual": "L(x,y) minus mean of its four axial neighbors; one-pixel border excluded",
    "grid": "4x4 cells assigned by floor(4*x/width), floor(4*y/height)",
    "block_grid": "mean absolute adjacent luminance difference at encoded multiples of eight versus other positions",
    "recompression": "RGB crop to JPEG quality 90, subsampling 2 (4:2:0), optimize False, progressive False",
    "origin_threshold": None,
}


def inspect_spatial(image):
    width, height = min(image.width, 256), min(image.height, 256)
    x0, y0 = ((image.width - width) // 2 // 8) * 8, ((image.height - height) // 2 // 8) * 8
    crop = image.crop((x0, y0, x0 + width, y0 + height)).convert("RGB")
    gray = crop.convert("L")
    pixels = list(gray.get_flattened_data())
    result = {
        "recipe": RECIPE,
        "region": {"x": x0, "y": y0, "width": width, "height": height},
        "units": "8-bit luminance levels (0 to 255); residual RMS is not sensor noise",
        "scope": "One native center region only; no camera attribution, tampering localization or origin classification",
    }
    if min(width, height) < 16:
        return {
            **result,
            "status": "INSUFFICIENT_REGION",
            "reason": "At least 16 pixels in each dimension required",
            "cells": [],
            "block_grid": None,
            "recompression": None,
        }
    sums, counts = [0.0] * 16, [0] * 16
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            pos = y * width + x
            residual = (
                pixels[pos]
                - (pixels[pos - 1] + pixels[pos + 1] + pixels[pos - width] + pixels[pos + width]) / 4
            )
            cell = (4 * y // height) * 4 + 4 * x // width
            sums[cell] += residual * residual
            counts[cell] += 1
    cells = [
        {
            "row": i // 4,
            "column": i % 4,
            "samples": counts[i],
            "residual_rms": math.sqrt(sums[i] / counts[i]) if counts[i] else None,
        }
        for i in range(16)
    ]
    grid = {}
    for axis in ("horizontal", "vertical"):
        boundary_sum = other_sum = 0
        boundary_n = other_n = 0
        for y in range(height):
            for x in range(width):
                if (axis == "horizontal" and x == 0) or (axis == "vertical" and y == 0):
                    continue
                pos = y * width + x
                neighbor = pos - (1 if axis == "horizontal" else width)
                delta = abs(pixels[pos] - pixels[neighbor])
                coordinate = x0 + x if axis == "horizontal" else y0 + y
                if coordinate % 8 == 0:
                    boundary_sum += delta
                    boundary_n += 1
                else:
                    other_sum += delta
                    other_n += 1
        boundary = boundary_sum / boundary_n if boundary_n else None
        other = other_sum / other_n if other_n else None
        grid[axis] = {
            "boundary_samples": boundary_n,
            "other_samples": other_n,
            "boundary_mae": boundary,
            "other_mae": other,
            "ratio": boundary / other if boundary is not None and other else None,
            "ratio_status": "DEFINED" if boundary is not None and other else "ZERO_BASELINE_OR_NO_BOUNDARIES",
        }
    encoded = io.BytesIO()
    crop.save(encoded, format="JPEG", quality=90, subsampling=2, optimize=False, progressive=False)
    with Image.open(io.BytesIO(encoded.getvalue())) as decoded:
        difference = ImageChops.difference(gray, decoded.convert("L"))
        statistics = ImageStat.Stat(difference)
        recompression = {
            "luminance_mae": statistics.mean[0],
            "luminance_rms": statistics.rms[0],
            "max_luminance_difference": difference.getextrema()[1],
            "scope": "Error from one deliberate re-encode, not a double-JPEG test or tampering map",
        }
    return {
        **result,
        "status": "COMPLETED",
        "cells": cells,
        "residual_rms": math.sqrt(math.fsum(sums) / sum(counts)),
        "block_grid": grid,
        "recompression": recompression,
    }
