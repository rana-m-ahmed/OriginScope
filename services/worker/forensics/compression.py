"""Bounded JPEG coefficient measurements and explicit aligned-history hypotheses."""

from importlib.metadata import version

FREQUENCIES = ((0, 1), (1, 0), (1, 1), (0, 2), (2, 0), (1, 2), (2, 1), (2, 2))
PRIOR_STEPS = (4, 8, 12, 16, 24, 32)
CODEC = "turbo210"
MIN_PHASE_WINDOW = 96
MIN_ACTIVE_COEFFICIENTS = 256
MIN_PHASE_MARGIN = 0.005


def inspect_shifted_grid(path):
    """Compare coefficient lattice distances on bounded windows shifted across all pixel phases."""
    from PIL import Image

    with Image.open(path) as image:
        image.draft("L", image.size)
        side = min(136, image.width, image.height)
        left = (image.width - side) // 16 * 8
        top = (image.height - side) // 16 * 8
        return measure_window(image, left, top, side)


def measure_window(image, left, top, side):
    import numpy as np

    blocks = (side - 7) // 8
    span = 8 * blocks
    raster = np.asarray(image.crop((left, top, left + side, top + side)).convert("L"), dtype=np.float64) - 128
    basis = np.cos(np.pi * np.arange(8)[:, None] * (2 * np.arange(8) + 1) / 16) * 0.5
    basis[0] /= np.sqrt(2)
    ys, xs = zip(*FREQUENCIES, strict=True)
    quantizers = np.asarray(PRIOR_STEPS)
    grid = []
    for dy in range(8):
        for dx in range(8):
            tiles = raster[dy : dy + span, dx : dx + span].reshape(blocks, 8, blocks, 8).transpose(0, 2, 1, 3)
            coefficients = (basis @ tiles @ basis.T)[:, :, ys, xs]
            normalized = coefficients[..., None] / quantizers
            distances = np.abs(normalized - np.rint(normalized))
            active = np.abs(coefficients) >= 2
            count = int(active.sum())
            grid.append(
                {
                    "offset_x": dx,
                    "offset_y": dy,
                    "active_coefficients": count,
                    "mean_fractional_lattice_distances": distances[active].mean(axis=0).tolist()
                    if count
                    else None,
                }
            )
    return {
        "crop_bounds": [left, top, side, side],
        "blocks_per_offset": blocks**2,
        "quantization_steps": list(PRIOR_STEPS),
        "grid": grid,
        "scope": "Decoded-luma research probe. Comparing shifted DCT lattices cannot establish prior grid, prior quality or number of saves.",
        "activity_floor": 2,
    }


def summarize_phase_window(measurement):
    distances = sorted(
        (
            min(cell["mean_fractional_lattice_distances"]),
            cell["offset_x"],
            cell["offset_y"],
            cell["active_coefficients"],
        )
        for cell in measurement["grid"]
        if cell["active_coefficients"] >= MIN_ACTIVE_COEFFICIENTS
    )
    if len(distances) != 64:
        return {"bounds": measurement["crop_bounds"], "phase": None, "margin": None}
    score, x, y, support = distances[0]
    return {
        "bounds": measurement["crop_bounds"],
        "phase": [x, y],
        "margin": distances[1][0] - score,
        "active_coefficients": support,
    }


def assess_shifted_grid(path):
    """A phase candidate requires the same separated minimum in independent image windows."""
    from PIL import Image

    base = {
        "status": "UNSUPPORTED",
        "phase": None,
        "windows": [],
        "scope": (
            "A phase is the location of a possible shifted 8-pixel grid, modulo 8. "
            "It cannot recover the full crop offset, identify a prior quality, or establish an editing history. "
            "A margin is a fractional lattice distance difference, without a probability interpretation."
        ),
    }
    with Image.open(path) as image:
        image.draft("L", image.size)
        side = min(136, 8 * (min(image.size) // 16))
        if side < MIN_PHASE_WINDOW:
            return {**base, "reason": "FOUR_DISJOINT_WINDOWS_REQUIRED"}
        right, bottom = ((length - side) // 8 * 8 for length in image.size)
        windows = [
            summarize_phase_window(measure_window(image, x, y, side)) for y in (0, bottom) for x in (0, right)
        ]
    base["windows"] = windows
    if any(item["phase"] is None for item in windows):
        return {**base, "reason": "INSUFFICIENT_ACTIVE_COEFFICIENTS"}
    first = windows[0]["phase"]
    base["status"] = "INCONCLUSIVE"
    if any(item["phase"] != first for item in windows):
        return {**base, "reason": "WINDOW_PHASES_DISAGREE"}
    if first == [0, 0]:
        return {**base, "reason": "CURRENT_GRID_MINIMUM"}
    if any(item["margin"] < MIN_PHASE_MARGIN for item in windows):
        return {**base, "reason": "PHASE_MINIMA_TOO_CLOSE"}
    return {**base, "status": "SHIFT_CANDIDATE", "phase": first, "reason": None}


def inspect(path, *, legacy=False, reliability=False):
    import jpeglib
    import numpy as np

    jpeglib.version.set(CODEC)
    jpeg = jpeglib.read_dct(str(path))
    if jpeg.width * jpeg.height > 8_000_000:
        raise ValueError("JPEG_COEFFICIENT_BUDGET")
    if not legacy and jpeg.jpeg_color_space.name not in {"JCS_GRAYSCALE", "JCS_YCbCr"}:
        return {"unavailable_reason": "JPEG_LUMA_COMPONENT_REQUIRED"}
    luma = jpeg.Y
    table = jpeg.qt[int(jpeg.quant_tbl_no[0])]
    # Exclude padded blocks at the edges when the raster is not an exact multiple of eight.
    rows, columns = jpeg.height // 8, jpeg.width // 8
    luma = luma[:rows, :columns]
    regions = []
    windows = [("full", 0, 0, columns, rows)]
    if min(rows, columns) >= 16:
        for y in range(2):
            for x in range(2):
                windows.append(
                    (
                        ("upper" if y == 0 else "lower") + (" left" if x == 0 else " right"),
                        x * (columns // 2),
                        y * (rows // 2),
                        (columns // 2) if x == 0 else columns,
                        (rows // 2) if y == 0 else rows,
                    )
                )
    for name, x, y, right, bottom in windows:
        ac = luma[y:bottom, x:right]
        measurements = []
        for v, u in FREQUENCIES:
            values = ac[:, :, v, u].astype(np.int32).ravel()
            current = int(table[v, u])
            counts = np.bincount(np.clip(values, -32, 32) + 32, minlength=65)
            counts_interior = counts[1:-1]
            bins = np.arange(-31, 32)
            hypotheses = []
            for prior in PRIOR_STEPS:
                if prior <= current:
                    continue
                # Ideal aligned requantization with ties away from zero.
                upstream = np.arange(-512, 513) * prior
                consecutive = np.sign(upstream) * ((2 * np.abs(upstream) + current) // (2 * current))
                impossible = ~np.isin(bins, consecutive)
                hypotheses.append(
                    {
                        "prior_step": prior,
                        "samples_in_ideal_gaps": int(counts_interior[impossible].sum()),
                        "gap_bins": int(impossible.sum()),
                        "in_range_samples": int(counts_interior.sum()),
                    }
                )
            measurements.append(
                {
                    "vertical_frequency": v,
                    "horizontal_frequency": u,
                    "current_step": current,
                    "histogram_minus_32_to_32": counts.tolist(),
                    "outer_bins_include_overflow": True,
                    "aligned_requantization_hypotheses": hypotheses,
                }
            )
        regions.append(
            {
                "name": name,
                "bounds": [x * 8, y * 8, (right - x) * 8, (bottom - y) * 8],
                "blocks": int(ac.shape[0] * ac.shape[1]),
                "measurements": measurements,
            }
        )
    return {
        "shape": [jpeg.width, jpeg.height],
        "coordinate_space": "original-encoded-pixels",
        "library": version("jpeglib"),
        "codec": CODEC,
        "profile": "RESEARCH_MEASUREMENTS",
        "quantization_tables": jpeg.qt.tolist(),
        "component_sampling": jpeg.samp_factor.tolist(),
        "regions": regions,
        "shifted_grid_probe": inspect_shifted_grid(path),
        **({"shifted_grid_assessment": assess_shifted_grid(path)} if reliability else {}),
        "limits": "Ideal gaps are measured without estimating a probability. Decode rounding, clipping and other processing can fill gaps. A shifted grid requires a separate model.",
    }
