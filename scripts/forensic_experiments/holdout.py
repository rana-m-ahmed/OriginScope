"""Re-evaluate frozen recipe pairs on new parent files. Raw child outputs stay in the experiment directory."""

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from scripts.evaluate_forensic_reliability import (
    COPY_CASES,
    JPEG_CASES,
    copy_variant,
    decode,
    encode,
    jpeg_variant,
    score_pairs,
)

COPY_RECIPES = ("geometric-correspondence-v3", "geometric-correspondence-v4")
JPEG_RECIPES = ("jpeg-coefficients-v4", "jpeg-coefficients-v5")
CHILD = """
import json,resource,time
from services.worker.forensics.engine_cpu import main
t=time.monotonic()
main()
r=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps([time.monotonic()-t,r.ru_utime+r.ru_stime,r.ru_maxrss]))
"""


def extra_copy(image, case):
    side = 56
    x, y = 78, 109
    px, py = (103, 130) if case == "overlap" else (411, 317)
    patch = image.crop((x, y, x + side, y + side))
    if case in ("scale", "combined"):
        patch = patch.resize((44, 44), Image.Resampling.BICUBIC)
    if case in ("affine", "combined"):
        patch = patch.transform(
            patch.size, Image.Transform.AFFINE, (1, 0.16, -3, 0.06, 1, -1), Image.Resampling.BICUBIC
        )
    if case == "noise":
        patch = Image.fromarray(
            np.clip(
                np.asarray(patch).astype(float)
                + np.random.default_rng(417).normal(0, 4, (*patch.size[::-1], 3)),
                0,
                255,
            ).astype(np.uint8)
        )
    out = image.copy()
    out.paste(patch, (px, py))
    if case == "combined":
        out = decode(encode(decode(encode(out, 82)), 65))
    return out, [[[x, y, side, side], [px, py, *patch.size]]]


def pixel_counts(shape, truth, pairs):
    target = np.zeros(shape[::-1], np.uint8)
    measured = target.copy()
    for pair in truth:
        for x, y, w, h in pair:
            target[y : y + h, x : x + w] = 1
    for pair in pairs:
        if pair.get("sample_polygons"):
            for polygon in pair["sample_polygons"]:
                cv2.fillConvexPoly(measured, np.rint(polygon).astype(np.int32), 1)
        elif pair.get("support_method") == "EXACT_NATIVE_LUMA_PATCHES":
            for match in pair["correspondences"]:
                for x, y in match:
                    cv2.rectangle(measured, (int(x) - 4, int(y) - 4), (int(x) + 4, int(y) + 4), 1, -1)
        else:
            # Sparse SIFT has no measured mask.
            continue
    return {
        "tp": int(np.count_nonzero(target & measured)),
        "fp": int(np.count_nonzero((1 - target) & measured)),
        "fn": int(np.count_nonzero(target & (1 - measured))),
    }


def run(task):
    source, method, case, root = task
    path = root / "sources" / source["name"]
    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == source["sha256"]
    with Image.open(path) as im:
        native = im.convert("RGB")
        image = native.resize((704, 544), Image.Resampling.LANCZOS)
    runid = f"{path.stem}-{method}-{case}"
    output = root / "variants" / runid
    if method == "copy":
        if case == "as_supplied":
            output = path
            shape = native.size
            truth = []
        else:
            if case in COPY_CASES:
                out, truth, _ = copy_variant(image, case)
            else:
                out, truth = extra_copy(image, case)
            out.save(output, format="PNG")
            shape = out.size
        recipes = COPY_RECIPES
    else:
        recipes = JPEG_RECIPES
        if case == "mixed_grid":
            left = decode(jpeg_variant(image, "aligned_55_90"))
            shifted = decode(jpeg_variant(image, "crop_3_5"))
            left.paste(shifted.crop((0, 0, 320, 300)), (192, 120))
            data = encode(left, 95)
            truth = "local_patch_unknown_global_phase"
        elif case == "multi_resize":
            data = encode(decode(jpeg_variant(image, "resize")).resize((400, 304)).resize((704, 544)), 82)
            truth = "negative"
        else:
            data = jpeg_variant(image, case)
            truth = JPEG_CASES[case]
        output.write_bytes(data)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    results = []
    for recipe in recipes:
        proc = subprocess.run(
            [
                sys.executable,
                "-c",
                CHILD,
                "copy_move" if method == "copy" else "jpeg_coefficients",
                str(output),
                recipe,
            ],
            capture_output=True,
            timeout=30,
            check=True,
        )
        raw, times = proc.stdout.splitlines()
        value = json.loads(raw)
        with gzip.open(root / "raw" / f"{runid}-{recipe}.json.gz", "wb") as f:
            f.write(raw)
        row = {
            "parent": source["name"],
            "case": case,
            "recipe": recipe,
            "truth": truth,
            "input_sha256": digest,
            "seconds_cpu_rss": json.loads(times),
        }
        if method == "copy":
            pairs = value["region_pairs"]
            row.update(
                candidates=len(pairs), pixels=pixel_counts(shape, truth, pairs), **score_pairs(pairs, truth)
            )
        else:
            assess = value["shifted_grid_assessment"]
            row.update(phase=assess["phase"], reason=assess["reason"], status=assess["status"])
        results.append(row)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    for sub in ("variants", "raw"):
        (args.root / sub).mkdir(exist_ok=True, parents=True)
    tasks = []
    for s in json.loads(args.manifest.read_bytes()):
        if "exclude_as_related_to" in s:
            continue
        for c in (*COPY_CASES, "as_supplied", "scale", "affine", "combined", "noise", "overlap"):
            tasks.append((s, "copy", c, args.root))
        for c in (*JPEG_CASES, "mixed_grid", "multi_resize"):
            tasks.append((s, "jpeg", c, args.root))
    with ThreadPoolExecutor(3) as pool, (args.root / "final.jsonl").open("w") as f:
        for rows in pool.map(run, tasks):
            for r in rows:
                f.write(json.dumps(r) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
