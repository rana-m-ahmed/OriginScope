"""Bounded native-raster Haar detail energy and model crop geometry, context only.

No trained classifier, sensor fingerprint, origin thresholds or third-party wavelet code.
"""

import math


def model_coverage(width, height):
    """Geometric projection of the pinned Resize(256), CenterCrop(224) recipe.

    Interpolation filters mix neighboring pixels, so this is geometric coverage,
    not an attribution mask or an exact receptive field.
    """
    short, long = min(width, height), max(width, height)
    resized_long = int(256 * long / short)
    rw, rh = (256, resized_long) if width <= height else (resized_long, 256)
    left, top = round((rw - 224) / 2), round((rh - 224) / 2)
    return {
        "recipe": "resize256-center224-geometry-v1",
        "reference_ids": ["R6"],
        "encoded_size": [width, height],
        "resized_size": [rw, rh],
        "resized_crop": {"x": left, "y": top, "width": 224, "height": 224},
        "encoded_region": {
            "x": left * width / rw,
            "y": top * height / rh,
            "width": 224 * width / rw,
            "height": 224 * height / rh,
        },
        "geometric_area_fraction": 224 * 224 / (rw * rh),
        "short_edge_upscaled": short < 256,
        "orientation": "encoded raster; no EXIF transpose",
        "scope": "Geometry if the pinned model runs; not proof of execution, pixel attribution or whole-image coverage. Interpolation extends sampling support.",
    }


def inspect_multiscale(image):
    """Three orthonormal 2-D Haar levels on a native center region, no padding."""
    width, height = min(image.width, 256) // 8 * 8, min(image.height, 256) // 8 * 8
    x0, y0 = (image.width - width) // 2 // 8 * 8, (image.height - height) // 2 // 8 * 8
    result = {
        "recipe": "native-haar3-v1",
        "reference_ids": ["R14", "R8"],
        "region": {"x": x0, "y": y0, "width": width, "height": height},
        "orientation": "encoded raster; RGB to Pillow L; no resize or EXIF transpose",
        "boundary": "Crop dimensions rounded down to multiples of eight; no padding",
        "units": "Squared orthonormal luminance coefficients; energy fractions relative to mean-centered input",
        "origin_threshold": None,
        "scope": "Texture/processing context only. Camera and generated images can overlap. No noise attribution, localization or origin decision.",
    }
    if not width or not height:
        return {**result, "status": "INSUFFICIENT_REGION", "levels": [], "detail_energy_fraction": None}
    pixels = list(
        image.crop((x0, y0, x0 + width, y0 + height)).convert("RGB").convert("L").get_flattened_data()
    )
    mean = math.fsum(pixels) / len(pixels)
    plane = [p - mean for p in pixels]
    input_energy = math.fsum(p * p for p in plane)
    levels, energy = [], 0.0
    w, h = width, height
    for level in range(1, 4):
        low, bands = [], [[], [], []]
        for y in range(0, h, 2):
            for x in range(0, w, 2):
                a, b = plane[y * w + x], plane[y * w + x + 1]
                c, d = plane[(y + 1) * w + x], plane[(y + 1) * w + x + 1]
                low.append((a + b + c + d) / 2)
                bands[0].append((a - b + c - d) / 2)
                bands[1].append((a + b - c - d) / 2)
                bands[2].append((a - b - c + d) / 2)
        energies = [math.fsum(v * v for v in band) for band in bands]
        energy += math.fsum(energies)
        levels.append(
            {
                "level": level,
                "native_support_pixels": 2**level,
                "coefficients_per_band": len(low),
                "mean_square": {
                    name: value / len(low)
                    for name, value in zip(("x_detail", "y_detail", "diagonal"), energies, strict=True)
                },
                "energy_fraction": {
                    name: value / input_energy if input_energy else None
                    for name, value in zip(("x_detail", "y_detail", "diagonal"), energies, strict=True)
                },
            }
        )
        plane, w, h = low, w // 2, h // 2
    return {
        **result,
        "status": "MEASURED",
        "input_centered_energy": input_energy,
        "input_variance": input_energy / len(pixels),
        "levels": levels,
        "remaining_lowpass_energy": math.fsum(v * v for v in plane),
        "detail_energy_fraction": energy / input_energy if input_energy else None,
        "fraction_status": "DEFINED" if input_energy else "ZERO_INPUT_VARIANCE",
    }
