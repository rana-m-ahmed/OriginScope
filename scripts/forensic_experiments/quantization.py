"""Research comparators for single/double quantization and registered, untransformed blocks."""

import argparse
import json
from pathlib import Path

import jpeglib
import numpy as np
from PIL import Image

from scripts.evaluate_forensic_reliability import encode
from services.worker.forensics.compression import FREQUENCIES


def shifted_likelihood(path, phase, prior_step):
    """A wrapped-normal lattice versus uniform residual model on active AC coefficients."""
    with Image.open(path) as im:
        im.draft("L", im.size)
        left, top = ((v // 2 - 64) // 8 * 8 + p for v, p in zip(im.size, phase, strict=True))
        raster = np.asarray(im.crop((left, top, left + 128, top + 128)).convert("L"), float) - 128
    basis = np.cos(np.pi * np.arange(8)[:, None] * (2 * np.arange(8) + 1) / 16) * 0.5
    basis[0] /= np.sqrt(2)
    blocks = raster.reshape(16, 8, 16, 8).transpose(0, 2, 1, 3)
    ac = (basis @ blocks @ basis.T)[:, :, tuple(v for v, u in FREQUENCIES), tuple(u for v, u in FREQUENCIES)]
    residual = ac / prior_step - np.rint(ac / prior_step)
    sigma = 0.15
    wrapped = sum(np.exp(-0.5 * ((residual + k) / sigma) ** 2) for k in (-1, 0, 1)) / (
        sigma * np.sqrt(2 * np.pi)
    )
    selected = np.abs(ac) > prior_step
    scores = np.log(0.5 + 0.5 * wrapped)
    regional = (scores * selected).sum(axis=2) / np.maximum(1, selected.sum(axis=2))
    return {
        "active": int(selected.sum()),
        "mean_log_ratio": float(scores[selected].mean()) if selected.any() else None,
        "block_sample": regional[:2, :3].tolist(),
    }


def translation_control(image, path):
    native = image.copy()
    patch = native.crop((48, 48, 112, 112))
    native.paste(patch, (352, 256))
    path.write_bytes(encode(native, 75))
    jpeg = jpeglib.read_dct(str(path))
    coeff = jpeg.Y.astype(float)
    q = jpeg.qt[int(jpeg.quant_tbl_no[0])]
    a = coeff[6:14, 6:14] * q

    def fraction(b):
        # Each interval has radius q/2. Overlap is necessary under the common-coefficient model.
        return float(np.mean(np.abs(a - b * q) <= q))

    return {
        "exact_aligned": fraction(coeff[32:40, 44:52]),
        "unrelated": fraction(coeff[20:28, 10:18]),
        "rotation_scale_noise": "NOT_APPLICABLE",
        "scope": "single known encoding, corresponding complete aligned blocks",
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("prior", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = []
    for split in ("development", "validation"):
        observations = json.loads((args.prior / f"{split}-observations.json").read_text())
        for item in observations:
            if item["recipe"] != "jpeg-coefficients-v4" or item["case"] not in (
                "aligned_55_90",
                "single_420",
                "crop_3_5",
                "resize",
            ):
                continue
            path = args.prior / "variants" / (Path(item["source"]).stem + "-jpeg-" + item["case"])
            row = {"source": item["source"], "case": item["case"], "truth": item["truth"], "phases": {}}
            for phase in {(0, 0), tuple(item["raw_phase"] or (0, 0))}:
                row["phases"][str(phase)] = {str(q): shifted_likelihood(path, phase, q) for q in (8, 16, 24)}
            if item["case"] == "single_420":
                with Image.open(path) as im:
                    row["quantization_control"] = translation_control(
                        im.convert("RGB"), args.output.parent / "registered-control.jpg"
                    )
            rows.append(row)
    args.output.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
