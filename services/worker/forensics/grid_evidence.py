"""Bounded, content-normalized boundary contrasts in encoded pixel coordinates."""

import numpy as np
from PIL import Image


def axis_contrast(raster):
    # Index i describes the edge immediately to the left of pixel i+1.
    gradient = np.abs(np.diff(raster, axis=1))
    left, middle, right = gradient[:, :-2], gradient[:, 1:-1], gradient[:, 2:]
    reference = (left + right) * 0.5
    contrast = (middle - reference) / (middle + reference + 6)
    active = (middle + reference >= 4) & (middle + reference <= 120)
    scores = []
    for phase in range(8):
        offset = (phase - 2) % 8
        values = contrast[:, offset::8][active[:, offset::8]]
        if len(values) < 64:
            return None
        scores.append(float(values.mean()))
    return scores


def local_grids(path):
    windows = []
    with Image.open(path) as im:
        im.draft("L", im.size)
        width, height = im.size
        side = min(160, min(width, height) // 16 * 8)
        if side < 64:
            return []
        for y in ((height // 4 - side // 2) // 8 * 8, (3 * height // 4 - side // 2) // 8 * 8):
            for x in ((width // 4 - side // 2) // 8 * 8, (3 * width // 4 - side // 2) // 8 * 8):
                region = np.asarray(im.crop((x, y, x + side, y + side)).convert("L"), dtype=np.float32)
                windows.append(
                    {"bounds": [x, y, side, side], "x": axis_contrast(region), "y": axis_contrast(region.T)}
                )
    return windows


def boundary_phase(windows, minimum_margin=0.015):
    votes = []
    for item in windows:
        if item["x"] is None or item["y"] is None:
            continue
        phase = []
        for scores in (item["x"], item["y"]):
            ranks = sorted(range(1, 8), key=scores.__getitem__, reverse=True)
            if scores[ranks[0]] - scores[ranks[1]] < minimum_margin or scores[ranks[0]] < minimum_margin:
                break
            phase.append(ranks[0])
        if len(phase) == 2:
            votes.append(phase)
    for vote in votes:
        if votes.count(vote) >= 3:
            return vote
    return None


def corroborate(assessment, center, windows, margin=0.015):
    if assessment["phase"] is not None:
        return assessment
    phase = boundary_phase(windows, margin)
    raw = [r for r in center["grid"] if r["mean_fractional_lattice_distances"]]
    if phase and len(raw) == 64:
        lowest = min(raw, key=lambda cell: min(cell["mean_fractional_lattice_distances"]))
        if phase == [lowest["offset_x"], lowest["offset_y"]]:
            return {
                **assessment,
                "status": "SHIFT_CANDIDATE",
                "phase": phase,
                "reason": "BOUNDARY_AND_DCT_AGREE",
            }
    return assessment
