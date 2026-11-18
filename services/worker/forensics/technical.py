"""Bounded structural/quality observations with no AI-origin classifier or thresholds."""

import hashlib
import json
import math
import sys
import warnings
from pathlib import Path

from PIL import Image, ImageStat, JpegImagePlugin
from PIL import __version__ as pillow_version

from .multiscale import inspect_multiscale, model_coverage
from .spatial import inspect_spatial

RECIPE = {
    "id": "bounded-raster-v1",
    "sample_max_edge": 256,
    "orientation": "encoded raster",
    "luminance": "Pillow RGB-to-L conversion",
    "resize": "bilinear",
    "origin_threshold": None,
}


def inspect_technical(path: Path, recipe="bounded-raster-v3") -> dict:
    if recipe not in ("bounded-raster-v1", "bounded-raster-v2", "bounded-raster-v3"):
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
            sample = image.convert("RGB")
            sample.thumbnail((256, 256), Image.Resampling.BILINEAR)
            gray = sample.convert("L")
            pixels = list(gray.get_flattened_data())
            width, height = gray.size
            dx = [
                (pixels[y * width + x] - pixels[y * width + x - 1]) ** 2
                for y in range(height)
                for x in range(1, width)
            ]
            dy = [
                (pixels[y * width + x] - pixels[(y - 1) * width + x]) ** 2
                for y in range(1, height)
                for x in range(width)
            ]
            gradients = dx + dy
            data["sample_statistics"] = {
                "width": width,
                "height": height,
                "pixels": len(pixels),
                "luminance_mean_0_255": ImageStat.Stat(gray).mean[0],
                "luminance_stddev": ImageStat.Stat(gray).stddev[0],
                "luminance_entropy_bits": gray.entropy(),
                "mean_squared_adjacent_difference": math.fsum(gradients) / len(gradients)
                if gradients
                else None,
                "near_black_fraction": sum(v <= 2 for v in pixels) / len(pixels),
                "near_white_fraction": sum(v >= 253 for v in pixels) / len(pixels),
            }
            if recipe in ("bounded-raster-v2", "bounded-raster-v3"):
                data["spatial_diagnostics"] = inspect_spatial(image)
            if recipe == "bounded-raster-v3":
                data["multiscale_diagnostics"] = inspect_multiscale(image)
                data["model_input_geometry"] = model_coverage(image.width, image.height)
    return data


if __name__ == "__main__":
    print(
        json.dumps(
            inspect_technical(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "bounded-raster-v3")
        )
    )
