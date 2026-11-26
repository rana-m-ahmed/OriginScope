"""Offline comparison on the previous development and validation parents. No application writes."""

import argparse
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from scripts.evaluate_forensic_reliability import score_pairs
from scripts.forensic_experiments.dense import field
from services.worker.forensics.local_matches import bounded_matches


def double_grid(path):
    """Compare idealized single and two-stage Laplace-quantized AC histograms."""
    import jpeglib

    jpeg = jpeglib.read_dct(str(path))
    y = jpeg.Y
    table = jpeg.qt[int(jpeg.quant_tbl_no[0])]
    regional = []
    for v, u in ((1, 0), (0, 1), (1, 1), (0, 2), (2, 0)):
        values = y[:, :, v, u].astype(float)
        q = float(table[v, u])
        scale = max(q, np.abs(values).mean() * q)

        def cdf(x, scale=scale):
            return 0.5 + 0.5 * np.sign(x) * (-np.expm1(-np.abs(x) / scale))

        bins = np.arange(-96, 97)
        single = np.maximum(cdf((bins + 0.5) * q) - cdf((bins - 0.5) * q), 1e-12)
        selected = values.clip(-96, 96).astype(int) + 96
        results = []
        for prior in (5, 9, 13, 18, 24, 32):
            if prior <= q:
                continue
            first = np.arange(-256, 257)
            probability = cdf((first + 0.5) * prior) - cdf((first - 0.5) * prior)
            assigned = np.sign(first) * np.floor(np.abs(first) * prior / q + 0.5)
            twice = np.bincount((assigned.clip(-96, 96) + 96).astype(int), weights=probability, minlength=193)
            # Fixed mixture permits codec rounding/clipping and prevents infinite odds.
            odds = np.log(0.85 * twice / single + 0.15)
            checker = (np.indices(values.shape).sum(axis=0) % 2) == 0
            logratio = odds[selected]
            results.append((float(logratio[checker].mean()), prior, logratio))
        if results:
            _, prior, scores = max(results, key=lambda row: row[0])
            regional.append(
                {
                    "frequency": [v, u],
                    "current_step": q,
                    "trial_step": prior,
                    "heldout_block_mean_log_ratio": float(scores[~checker].mean()),
                    "sample_blocks": scores[:2, :3].tolist(),
                }
            )
    return regional


def published(path, root):
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder) / "image.ppm"
        with Image.open(path) as im:
            im.convert("RGB").save(p)
        results = {}
        for name, tool, args, pattern in (
            ("ZERO", "zero", [], "main grid found: #\\d+ \\((\\d+),(\\d+)\\)"),
            ("GOD", "god", ["128"], "most meaningful JPEG grid origin \\((\\d+),(\\d+)\\)"),
        ):
            start = time.monotonic()
            proc = subprocess.run(
                [str(root / name / tool), str(p), *args],
                cwd=folder,
                check=False,
                capture_output=True,
                text=True,
                timeout=30,
            )
            hit = re.search(pattern, proc.stdout)
            results[name] = {
                "phase": list(map(int, hit.groups())) if hit else None,
                "raw": proc.stdout,
                "exit": proc.returncode,
                "seconds": time.monotonic() - start,
            }
        return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("previous", type=Path)
    parser.add_argument("experiment", type=Path)
    parser.add_argument("mode", choices=["dense", "jpeg", "sparse", "akaze"])
    args = parser.parse_args()
    output = []
    cv2.setNumThreads(1)
    for split in ("development", "validation"):
        cases = json.loads((args.previous / f"{split}-observations.json").read_text())
        for r in cases:
            case = r["case"]
            if args.mode == "jpeg":
                if r["recipe"] != "jpeg-coefficients-v4" or case not in (
                    "single_420",
                    "crop_3_5",
                    "aligned_55_90",
                    "aligned_90_55",
                    "rotate_12",
                    "resize",
                ):
                    continue
                path = args.previous / "variants" / (Path(r["source"]).stem + "-jpeg-" + case)
                results = published(path, args.experiment)
                results["aligned_model"] = double_grid(path)
                output.append({"split": split, "file": path.name, "truth": r["truth"], "models": results})
            else:
                if r["recipe"] != "geometric-correspondence-v3" or case not in (
                    "jpeg42",
                    "rotated42",
                    "pristine",
                    "exact42",
                ):
                    continue
                path = args.previous / "variants" / (Path(r["source"]).stem + "-copy-" + case + ".png")
                im = np.asarray(Image.open(path).convert("RGB"))
                label = r["truth"]
                if args.mode == "dense":
                    im = cv2.resize(im, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
                    label = (np.asarray(label) * 0.5).tolist()
                    configs = [
                        (family, size, affine)
                        for family in ("rgb", "zernike", "dct")
                        for size in (8, 16)
                        for affine in ([False, True] if family == "zernike" else [False])
                    ]
                else:
                    configs = (
                        [("akaze", 0.73, True, 2400)]
                        if args.mode == "akaze"
                        else [
                            ("sift", ratio, mutual, count)
                            for ratio, mutual, count in (
                                (0.73, True, 900),
                                (0.73, True, 2400),
                                (0.73, False, 2400),
                                (0.85, True, 2400),
                            )
                        ]
                    )
                for config in configs:
                    start = time.monotonic()
                    if args.mode == "dense":
                        pairs = field(im, *config)
                    else:
                        name, ratio, mutual, count = config
                        pairs = bounded_matches(
                            cv2.cvtColor(im, cv2.COLOR_RGB2GRAY),
                            extractor=name,
                            ratio=ratio,
                            mutual=mutual,
                            count=count,
                        )
                    output.append(
                        {
                            "split": split,
                            "source": r["source"],
                            "case": case,
                            "config": config,
                            "seconds": time.monotonic() - start,
                            "candidates": len(pairs),
                            **score_pairs(pairs, label),
                        }
                    )
    (args.experiment / f"comparison-{args.mode}.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
