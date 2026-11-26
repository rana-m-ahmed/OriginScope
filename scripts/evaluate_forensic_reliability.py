"""Pinned CPU-only JPEG and copy-move evaluation. Run from the repository root."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations, product
from pathlib import Path
from random import Random
from statistics import median

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

METHODS = {
    "jpeg": ("jpeg_coefficients", "jpeg-coefficients-v3", "jpeg-coefficients-v4"),
    "copy": ("copy_move", "geometric-correspondence-v2", "geometric-correspondence-v3"),
}
JPEG_CASES = {
    "single_420": "negative",
    "single_444": "negative",
    "aligned_55_90": "negative",
    "aligned_90_55": "negative",
    "crop_3_5": [5, 3],
    "crop_1_6": [7, 2],
    "resize": "negative",
    "rotate_90": "negative",
    "rotate_12": "negative",
    "triple_aligned": "negative",
    "screen_like": "negative",
}
COPY_CASES = {
    "exact24": (24, "exact"),
    "exact42": (42, "exact"),
    "exact64": (64, "exact"),
    "exact104": (104, "exact"),
    "rotated42": (42, "rotation"),
    "jpeg42": (42, "jpeg"),
    "jpeg104": (104, "jpeg"),
    "low_texture42": (42, "low_texture"),
    "contrast104": (104, "contrast"),
    "blur104": (104, "blur"),
    "large_frame42": (42, "exact"),
    "two_regions": (42, "two"),
    "pristine": (0, "negative"),
    "ordinary_export": (0, "negative"),
}
CHILD = """
import json, resource, sys, time
from services.worker.forensics.deep_cpu import main
start = time.monotonic()
main()
print(json.dumps({'wall_seconds': time.monotonic()-start, 'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
"""


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def cached_source(source, directory):
    path = directory / source["filename"]
    if not path.exists():
        with urllib.request.urlopen(source["url"], timeout=20) as response:
            path.write_bytes(response.read())
    if sha(path.read_bytes()) != source["sha256"]:
        raise ValueError(f"Source digest mismatch for {path.name}")
    return path


def encode(image, quality, subsampling=2):
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=quality, subsampling=subsampling)
    return buffer.getvalue()


def decode(payload):
    with Image.open(io.BytesIO(payload)) as image:
        return image.convert("RGB")


def jpeg_variant(image, case):
    if case == "single_420":
        return encode(image, 85)
    if case == "single_444":
        return encode(image, 85, 0)
    if case == "screen_like":
        padded = ImageOps.expand(image.resize((640, 480), Image.Resampling.LANCZOS), border=24, fill="white")
        return encode(padded, 85)
    pre = decode(encode(image, 90 if case == "aligned_90_55" else 55))
    if case == "crop_3_5":
        pre = pre.crop((3, 5, *pre.size))
    elif case == "crop_1_6":
        pre = pre.crop((1, 6, *pre.size))
    elif case == "resize":
        pre = pre.resize((584, 440), Image.Resampling.LANCZOS)
    elif case == "rotate_90":
        pre = pre.transpose(Image.Transpose.ROTATE_90)
    elif case == "rotate_12":
        pre = pre.rotate(12, Image.Resampling.BICUBIC, expand=True)
    elif case == "triple_aligned":
        pre = decode(encode(pre, 90))
    return encode(pre, {"aligned_90_55": 55, "triple_aligned": 75}.get(case, 90))


def choose_crop(image, side, low_texture):
    coordinates = list(product((32, 83, 134, 185), (38, 93, 148, 203)))

    def entropy(point):
        x, y = point
        return image.crop((x, y, x + side, y + side)).convert("L").entropy()

    choose = min if low_texture else max
    return choose(coordinates, key=entropy)


def copy_variant(image, case):
    side, transform = COPY_CASES[case]
    if case == "pristine":
        return image, [], []
    if case == "ordinary_export":
        return decode(encode(image.resize((560, 448), Image.Resampling.LANCZOS), 70)), [], []
    if case == "large_frame42":
        image = image.resize((1456, 1088), Image.Resampling.LANCZOS)
    x, y = choose_crop(image, side, transform == "low_texture")
    px, py = image.width - 194, image.height - 233
    placements = [(x, y, px, py)]
    if transform == "two":
        # Separate areas with exactly the same displacement.
        placements = [(42, 55, 400, 233), (150, 210, 508, 388)]
    truth, entropy = [], []
    result = image.copy()
    for x, y, px, py in placements:
        patch = image.crop((x, y, x + side, y + side))
        entropy.append(patch.convert("L").entropy())
        if transform == "rotation":
            patch = patch.rotate(16, Image.Resampling.BICUBIC)
        if transform == "contrast":
            patch = ImageEnhance.Brightness(ImageEnhance.Contrast(patch).enhance(1.23)).enhance(1.10)
        if transform == "blur":
            patch = patch.filter(ImageFilter.GaussianBlur(1))
        result.paste(patch, (px, py))
        truth.append([[x, y, side, side], [px, py, side, side]])
    if transform == "jpeg":
        result = decode(encode(result, 65))
    return result, truth, entropy


def iou(a, b):
    x, y, w, h = a
    u, v, s, t = b
    area = max(0, min(x + w, u + s) - max(x, u)) * max(0, min(y + h, v + t) - max(y, v))
    return area / (w * h + s * t - area)


def pair_iou(pair, truth):
    a, b = pair["region_a"], pair["region_b"]
    c, d = truth
    return max(min(iou(a, c), iou(b, d)), min(iou(a, d), iou(b, c)))


def score_pairs(candidates, truth):
    matrix = [[pair_iou(pair, target) for target in truth] for pair in candidates]
    # Model-independent enumeration is cheap for the bounded three pairs and at most two targets.
    best = max(
        (
            [matrix[row][col] for row, col in zip(rows, cols, strict=True) if matrix[row][col] >= 0.15]
            for count in range(min(len(candidates), len(truth)) + 1)
            for rows in permutations(range(len(candidates)), count)
            for cols in permutations(range(len(truth)), count)
        ),
        key=lambda matches: (len(matches), sum(matches)),
    )
    eligible = sum(any(score >= 0.15 for score in row) for row in matrix)
    return {"localized": len(best), "matched_pair_ious": best, "duplicate_candidates": eligible - len(best)}


def child(method, path, recipe):
    stage = METHODS[method][0]
    started = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-c", CHILD, stage, str(path), recipe],
        capture_output=True,
        check=True,
        timeout=18,
    )
    finding, timings = map(json.loads, result.stdout.splitlines())
    return finding, {**timings, "end_to_end_seconds": time.monotonic() - started}


def run_case(task):
    source, path, method, case, variants = task
    original = case == "source_jpeg"
    with Image.open(path) as image:
        canvas = image.convert("RGB").resize((704, 544), Image.Resampling.LANCZOS)
    target = variants / f"{path.stem}-{method}-{case}"
    truth, texture = [], []
    if method == "jpeg":
        payload = path.read_bytes() if original else jpeg_variant(canvas, case)
        target.write_bytes(payload)
    else:
        target = target.with_suffix(".png")
        raster, truth, texture = copy_variant(canvas, case)
        raster.save(target)
        payload = target.read_bytes()
    rows = []
    for recipe in METHODS[method][1:]:
        finding, timings = child(method, target, recipe)
        row = {
            "source": source["filename"],
            "split": source["split"],
            "method": method,
            "case": case,
            "recipe": recipe,
            "input_sha256": sha(payload),
            **timings,
        }
        if method == "jpeg":
            grid = finding["shifted_grid_probe"]["grid"]
            ranked = sorted(
                (min(cell["mean_fractional_lattice_distances"]), cell["offset_x"], cell["offset_y"])
                for cell in grid
                if cell["mean_fractional_lattice_distances"]
            )
            raw_phase = list(ranked[0][1:]) if ranked else None
            assessment = finding.get("shifted_grid_assessment")
            row.update(
                truth=JPEG_CASES.get(case, "unknown"),
                raw_phase=raw_phase,
                assessment=assessment,
                phase=assessment["phase"] if assessment else raw_phase if raw_phase != [0, 0] else None,
            )
        else:
            candidates = finding["region_pairs"]
            row.update(
                truth=truth,
                texture_entropy=texture,
                shape=finding["shape"],
                candidates=len(candidates),
                support_methods=[pair.get("support_method", "GEOMETRIC_SIFT") for pair in candidates],
                regions=[[pair["region_a"], pair["region_b"]] for pair in candidates],
                **score_pairs(candidates, truth),
            )
        rows.append(row)
    return rows


def ratio(num, den):
    return num / den if den else None


def summarize(rows):
    positives = [x for x in rows if x["truth"] and not isinstance(x["truth"], str)]
    if rows[0]["method"] == "jpeg":
        negative = [x for x in rows if x["truth"] == "negative"]
        return {
            "exact_phase_recovered": sum(x["phase"] == x["truth"] for x in positives),
            "eligible_shifted_crops": len(positives),
            "wrong_accepted_crop_phases": sum(
                x["phase"] is not None and x["phase"] != x["truth"] for x in positives
            ),
            "false_recovery": sum(x["phase"] is not None for x in negative),
            "negative_cases": len(negative),
        }
    negative = [x for x in rows if not x["truth"]]
    candidates = sum(x["candidates"] for x in rows)
    localized = sum(x["localized"] for x in rows)
    ious = [value for x in rows for value in x["matched_pair_ious"]]
    return {
        "localized_pairs": localized,
        "true_pairs": sum(len(x["truth"]) for x in positives),
        "candidates": candidates,
        "pair_precision": ratio(localized, candidates),
        "image_precision": ratio(
            sum(x["candidates"] > 0 for x in positives), sum(x["candidates"] > 0 for x in rows)
        ),
        "image_recall": ratio(sum(x["candidates"] > 0 for x in positives), len(positives)),
        "localized_image_recall": ratio(sum(x["localized"] > 0 for x in positives), len(positives)),
        "pair_recall": ratio(localized, sum(len(x["truth"]) for x in positives)),
        "median_min_pair_iou": median(ious) if ious else None,
        "negative_candidates": sum(x["candidates"] for x in negative),
        "negative_views": len(negative),
        "duplicate_candidates": sum(x["duplicate_candidates"] for x in rows),
    }


def bootstrap(rows, field):
    by_source = {
        name: [r for r in rows if r["source"] == name] for name in sorted({r["source"] for r in rows})
    }
    populations = list(by_source.values())
    rng = Random(417)
    values = []
    for _ in range(2000):
        sample = [r for group in rng.choices(populations, k=len(populations)) for r in group]
        value = summarize(sample)[field]
        if value is not None:
            values.append(value)
    values.sort()
    return [values[int((len(values) - 1) * q)] for q in (0.025, 0.975)] if values else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("split", choices=("development", "validation", "final"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    for path, digest in manifest["frozen_implementation"].items():
        if sha(Path(path).read_bytes()) != digest:
            raise ValueError(f"Implementation differs from frozen evaluation: {path}")
    source_directory, variants = args.scratch / "sources", args.scratch / "variants"
    source_directory.mkdir(parents=True, exist_ok=True)
    variants.mkdir(parents=True, exist_ok=True)
    tasks = []
    for source in manifest["sources"]:
        if source["split"] != args.split:
            continue
        path = cached_source(source, source_directory)
        tasks.extend((source, path, "jpeg", case, variants) for case in JPEG_CASES)
        if path.suffix.lower() in {".jpg", ".jpeg"}:
            tasks.append((source, path, "jpeg", "source_jpeg", variants))
        tasks.extend((source, path, "copy", case, variants) for case in COPY_CASES)
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = [row for result in pool.map(run_case, tasks) for row in result]
    summary = {}
    for method, recipes in METHODS.items():
        for recipe in recipes[1:]:
            selected = [x for x in rows if x["recipe"] == recipe]
            stats = summarize(selected)
            stats["median_wall_seconds"] = median(r["wall_seconds"] for r in selected)
            stats["max_rss_kib"] = max(r["peak_rss_kib"] for r in selected)
            if method == "copy":
                stats["pair_recall_source_bootstrap_95"] = bootstrap(selected, "pair_recall")
                stats["pair_precision_source_bootstrap_95"] = bootstrap(selected, "pair_precision")
            summary[recipe] = stats
    (args.scratch / f"{args.split}-observations.json").write_text(json.dumps(rows, indent=2) + "\n")
    (args.scratch / f"{args.split}-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
