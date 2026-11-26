"""Bounded native-raster observations of periodic boundaries and local detail."""

import math

from PIL import ImageStat

RECIPE = {
    "id": "native-region-phase-v1",
    "orientation": "encoded raster; no EXIF transpose or resizing",
    "region": "five disjoint corner/center squares; origins aligned to multiples of eight",
    "size": "largest multiple of eight no greater than 96 or one third of the short edge",
    "phase": "mean absolute adjacent luminance difference by right/bottom pixel coordinate modulo eight",
    "residual": "luminance minus mean of four axial neighbors, excluding region border",
    "origin_threshold": None,
}


def phase_profile(pixels, side, *, vertical):
    totals = [0] * 8
    stride, line_stride = (side, 1) if vertical else (1, side)
    for line in range(side):
        offset = line * line_stride
        # Start at eight so every phase has equal support, including phase zero.
        for coordinate in range(8, side):
            index = offset + coordinate * stride
            totals[coordinate % 8] += abs(pixels[index] - pixels[index - stride])
    samples = side * (side // 8 - 1)
    means = [total / samples for total in totals]
    peak = max(totals)
    return {
        "samples_per_phase": samples,
        "phase_mae": means,
        "peak_phases": [phase for phase, total in enumerate(totals) if peak > 0 and total == peak],
        "encoded_boundary_excess_mae": means[0] - sum(means[1:]) / 7,
        "status": "MEASURED" if peak else "ZERO_ADJACENT_DIFFERENCE",
    }


def inspect_regions(image, *, exposure=False):
    side = min(96, min(image.size) // 24 * 8)
    scope = {
        "recipe": {
            **RECIPE, "id": "native-region-context-v2",
            "quality_context": "Mean, standard deviation, fractions within two levels of black and white.",
        } if exposure else RECIPE,
        "units": "8-bit luminance levels",
        "limitations": (
            "Sampled raster structure only. Scene edges, textures and processing can all create "
            "periodicity. Local detail is not sensor noise, and these windows do not localize tampering."
        ),
    }
    if side < 16:
        return {**scope, "status": "INSUFFICIENT_REGION", "sampled_pixels": 0, "regions": []}
    right, bottom = (image.width - side) // 8 * 8, (image.height - side) // 8 * 8
    center_x, center_y = (image.width - side) // 16 * 8, (image.height - side) // 16 * 8
    windows = (
        ("top_left", 0, 0),
        ("top_right", right, 0),
        ("center", center_x, center_y),
        ("bottom_left", 0, bottom),
        ("bottom_right", right, bottom),
    )
    regions = []
    for name, x, y in windows:
        gray = image.crop((x, y, x + side, y + side)).convert("RGB").convert("L")
        pixels = gray.get_flattened_data()
        # Compare detail between equally sized windows without retaining any pixels in the result.
        residual_energy_times_16 = sum(
            (4 * pixels[i] - pixels[i - 1] - pixels[i + 1] - pixels[i - side] - pixels[i + side]) ** 2
            for row in range(1, side - 1)
            for i in range(row * side + 1, (row + 1) * side - 1)
        )
        if exposure:
            quality = ImageStat.Stat(gray)
        regions.append(
            {
                "id": name,
                "region": {"x": x, "y": y, "width": side, "height": side},
                "residual_rms": math.sqrt(residual_energy_times_16 / (16 * (side - 2) ** 2)),
                **({"luminance_context": {
                    "mean": quality.mean[0],
                    "standard_deviation": quality.stddev[0],
                    "near_black_fraction": sum(v <= 2 for v in pixels) / len(pixels),
                    "near_white_fraction": sum(v >= 253 for v in pixels) / len(pixels),
                    "samples": len(pixels),
                }} if exposure else {}),
                "horizontal": phase_profile(pixels, side, vertical=False),
                "vertical": phase_profile(pixels, side, vertical=True),
            }
        )
    return {**scope, "status": "MEASURED", "sampled_pixels": len(regions) * side**2, "regions": regions}
