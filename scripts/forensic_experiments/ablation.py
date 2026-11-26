"""Additional diagnostics on the four prior validation parents. Never used to select final thresholds."""

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from scripts.evaluate_forensic_reliability import score_pairs
from scripts.forensic_experiments.dense import field
from services.worker.forensics.copy_move import same_region_pair
from services.worker.forensics.local_matches import bounded_matches


def regional_matches(gray, threshold, tile_quota=False):
    detector = cv2.SIFT_create(nfeatures=2400, contrastThreshold=threshold)
    pts, desc = detector.detectAndCompute(gray, None)
    if desc is None:
        return np.empty((0, 2, 2))
    if tile_quota:
        # Limit feature crowding in textured areas, retaining the most distinct responses in each tile.
        occupy = {}
        keep = []
        for i in sorted(range(len(pts)), key=lambda i: -pts[i].response):
            x, y = pts[i].pt
            pos = (int(x // 96), int(y // 96))
            if occupy.get(pos, 0) < 32:
                keep.append(i)
                occupy[pos] = occupy.get(pos, 0) + 1
        pts, desc = [pts[i] for i in keep], desc[keep]
    positions = np.array([p.pt for p in pts])
    if len(pts) < 8:
        return np.empty((0, 2, 2))
    cv2.setRNGSeed(417)
    matcher = cv2.FlannBasedMatcher({"algorithm": 1, "trees": 4}, {"checks": 48})
    accepted = {}
    for i, row in enumerate(matcher.knnMatch(desc, desc, k=8)):
        other = [m for m in row if np.linalg.norm(positions[i] - positions[m.trainIdx]) >= 32]
        if len(other) >= 2 and other[0].distance < 0.73 * other[1].distance:
            accepted[i] = other[0].trainIdx
    return np.asarray(
        [[positions[i], positions[j]] for i, j in accepted.items() if i < j and accepted.get(j) == i]
    ).reshape(-1, 2, 2)


def translation_clusters(matches, radius, minimum):
    output = []
    if not len(matches):
        return output
    moves = matches[:, 1] - matches[:, 0]
    for i, motion in enumerate(moves):
        members = (np.linalg.norm(moves - motion, axis=1) <= 2) & (
            np.linalg.norm(matches[:, 0] - matches[i, 0], axis=1) <= radius
        )
        samples = matches[members]
        if len(np.unique(np.rint(samples[:, 0]), axis=0)) < minimum:
            continue
        regions = []
        for side in (0, 1):
            points = samples[:, side]
            regions.append([*(points.min(axis=0) - 3).tolist(), *(np.ptp(points, axis=0) + 6).tolist()])
        pair = {"region_a": regions[0], "region_b": regions[1]}
        if not any(same_region_pair(pair, p) for p in output):
            output.append(pair)
        if len(output) == 3:
            break
    return output


def main():
    p = argparse.ArgumentParser()
    p.add_argument("prior", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    cv2.setNumThreads(1)
    rows = []
    for item in json.loads((args.prior / "validation-observations.json").read_text()):
        if item["recipe"] != "geometric-correspondence-v3" or item["case"] not in (
            "rotated42",
            "jpeg42",
            "exact42",
            "pristine",
            "two_regions",
        ):
            continue
        source, case = item["source"], item["case"]
        file = args.prior / "variants" / f"{Path(source).stem}-copy-{case}.png"
        rgb = np.asarray(Image.open(file).convert("RGB"))
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

        def record(config, pairs, start, truth=item["truth"], source=source, case=case):
            rows.append(
                {
                    "source": source,
                    "case": case,
                    "config": config,
                    "candidates": len(pairs),
                    "seconds": time.monotonic() - start,
                    **score_pairs(pairs, truth),
                }
            )

        for threshold in (0.012, 0.04):
            for tiles in (False, True):
                start = time.monotonic()
                matches = regional_matches(gray, threshold, tiles)
                for radius, minimum in ((36, 2), (36, 4), (64, 2)):
                    pairs = translation_clusters(matches, radius, minimum)
                    record(["translation", threshold, tiles, radius, minimum], pairs, start)
        start = time.monotonic()
        sparse = bounded_matches(gray)
        record(["local_warp"], sparse, start)
        start = time.monotonic()
        dense = field(rgb, "zernike", 8, True)
        record(["dense_full", 8], dense, start)
        combined = sparse + dense
        record(["union_before_suppression"], combined, start)
        unique = []
        for pair in combined:
            if not any(same_region_pair(pair, x) for x in unique):
                unique.append(pair)
        record(["union_after_suppression"], unique[:3], start)
    args.output.write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
