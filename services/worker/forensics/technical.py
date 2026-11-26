"""Bounded structural/quality observations with no AI-origin classifier or thresholds."""

import hashlib
import json
import math
import sys
import warnings
from itertools import chain
from pathlib import Path

from PIL import Image, ImageStat, JpegImagePlugin
from PIL import __version__ as pillow_version

from .multiscale import inspect_multiscale, model_coverage
from .regions import inspect_regions
from .spatial import inspect_spatial

# The direct helper is also used by historical evaluation scripts. Queued
# analysis always passes its own frozen recipe explicitly.
DEFAULT_RECIPE = "bounded-raster-v3"
REGIONAL_RECIPE = "bounded-raster-v4"
EXPOSURE_RECIPE = "bounded-raster-v5"
RECIPES = ("bounded-raster-v1", "bounded-raster-v2", DEFAULT_RECIPE, REGIONAL_RECIPE, EXPOSURE_RECIPE)
RECIPE = {
    "id": "bounded-raster-v1",
    "sample_max_edge": 256,
    "orientation": "encoded raster",
    "luminance": "Pillow RGB-to-L conversion",
    "resize": "bilinear",
    "origin_threshold": None,
}


def inspect_technical(path: Path, recipe=DEFAULT_RECIPE) -> dict:
    if recipe not in RECIPES:
        raise ValueError("UNKNOWN_TECHNICAL_RECIPE")
    Image.MAX_IMAGE_PIXELS = 30_000_000
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path) as image:
            if image.width * image.height > 30_000_000:
                raise ValueError("PIXEL_LIMIT")
            image.load()
            icc = image.info.get("icc_profile", b"")
            data = {
                "format": image.format,
                "encoded_width": image.width,
                "encoded_height": image.height,
                "color_mode": image.mode,
                "frames": getattr(image, "n_frames", 1),
                "alpha_channel": "A" in image.getbands() or "transparency" in image.info,
                "icc_profile_present": bool(icc),
                "icc_profile_bytes": len(icc),
                "icc_profile_sha256": hashlib.sha256(icc).hexdigest() if icc else None,
                "jpeg_progressive": bool(image.info.get("progressive")),
                "jpeg_quantization_tables": None,
                "jpeg_chroma_sampling": None,
                "pillow_version": pillow_version,
                "recipe": {**RECIPE, "id": recipe},
            }
            if image.format == "JPEG":
                tables = getattr(image, "quantization", {}) or {}
                data["jpeg_quantization_tables"] = {str(k): list(v) for k, v in tables.items()}
                data["jpeg_chroma_sampling"] = {0: "4:4:4", 1: "4:2:2", 2: "4:2:0"}.get(
                    JpegImagePlugin.get_sampling(image), "unknown"
                )
                data["jpeg_tables_sha256"] = hashlib.sha256(
                    json.dumps(data["jpeg_quantization_tables"], sort_keys=True).encode()
                ).hexdigest()
            if image.format == "PNG":
                with path.open("rb") as handle:
                    header = handle.read(33)
                data["png_bit_depth"] = header[24]
                data["png_color_type"] = header[25]
            if recipe in RECIPES[1:]:
                data["spatial_diagnostics"] = inspect_spatial(image)
            if recipe in RECIPES[2:]:
                data["multiscale_diagnostics"] = inspect_multiscale(image)
                data["model_input_geometry"] = model_coverage(image.width, image.height)
            if recipe in (REGIONAL_RECIPE, EXPOSURE_RECIPE):
                data["native_region_diagnostics"] = inspect_regions(image, exposure=recipe == EXPOSURE_RECIPE)
            # Native measurements are finished. Thumbnail the loaded RGB image in place
            # to avoid allocating a second full-size RGB raster.
            sample = image if image.mode == "RGB" else image.convert("RGB")
            sample.thumbnail((256, 256), Image.Resampling.BILINEAR)
            gray = sample.convert("L")
            pixels = list(gray.get_flattened_data())
            width, height = gray.size
            dx = (
                (pixels[y * width + x] - pixels[y * width + x - 1]) ** 2
                for y in range(height)
                for x in range(1, width)
            )
            dy = (
                (pixels[y * width + x] - pixels[(y - 1) * width + x]) ** 2
                for y in range(1, height)
                for x in range(width)
            )
            adjacent_pairs = height * (width - 1) + width * (height - 1)
            statistics = ImageStat.Stat(gray)
            data["sample_statistics"] = {
                "width": width,
                "height": height,
                "pixels": len(pixels),
                "luminance_mean_0_255": statistics.mean[0],
                "luminance_stddev": statistics.stddev[0],
                "luminance_entropy_bits": gray.entropy(),
                "mean_squared_adjacent_difference": math.fsum(chain(dx, dy)) / adjacent_pairs
                if adjacent_pairs
                else None,
                "near_black_fraction": sum(v <= 2 for v in pixels) / len(pixels),
                "near_white_fraction": sum(v >= 253 for v in pixels) / len(pixels),
            }
    return data


if __name__ == "__main__":
    requested_recipe = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_RECIPE
    print(json.dumps(inspect_technical(Path(sys.argv[1]), requested_recipe)))
