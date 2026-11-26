"""Mutual local descriptor proposals verified on transformed, textured luma samples."""

import cv2
import numpy as np

from .copy_move import distinct_neighbours, same_region_pair

GRID = np.stack(np.meshgrid(np.arange(-12, 13), np.arange(-12, 13)), axis=-1).astype(np.float32)


def photometric_support(gray, center, other, linear):
    first = GRID + center
    second = GRID @ linear.T + other
    for points in (first, second):
        if (
            points.min() < 1
            or points[:, :, 0].max() >= gray.shape[1] - 1
            or points[:, :, 1].max() >= gray.shape[0] - 1
        ):
            return None
    patches = [
        cv2.remap(gray, p.astype(np.float32), None, cv2.INTER_LINEAR).astype(np.float32)
        for p in (first, second)
    ]
    correlations = []
    for y in (0, 13):
        for x in (0, 13):
            a, b = (p[y : y + 12, x : x + 12] for p in patches)
            if min(a.std(), b.std()) < 6:
                return None
            correlations.append(float(np.mean((a - a.mean()) * (b - b.mean())) / (a.std() * b.std())))
    if min(correlations) < 0.92 or np.mean(correlations) < 0.97:
        return None
    return first, second, correlations


def bounded_matches(
    gray, *, extractor="sift", ratio=0.73, mutual=True, contrast=0.018, count=2400, surround=True
):
    cv2.setRNGSeed(417)
    if extractor == "akaze":
        detector = cv2.AKAZE_create(threshold=0.00065)
    else:
        detector = cv2.SIFT_create(nfeatures=count, contrastThreshold=contrast)
    points, desc = detector.detectAndCompute(gray, None)
    if desc is None or len(points) < 10:
        return []
    order = sorted(range(len(points)), key=lambda i: -points[i].response)[:count]
    points = [points[i] for i in order]
    desc = desc[order]
    positions = [p.pt for p in points]
    matcher = (
        cv2.BFMatcher(cv2.NORM_HAMMING)
        if extractor == "akaze"
        else cv2.FlannBasedMatcher({"algorithm": 1, "trees": 4}, {"checks": 48})
    )
    nearest = {}
    for i, row in enumerate(matcher.knnMatch(desc, desc, k=8)):
        a = np.array(positions[i])
        competitors = distinct_neighbours(
            [v for v in row if np.linalg.norm(a - positions[v.trainIdx]) >= 32], positions
        )
        if len(competitors) >= 2 and competitors[0].distance < ratio * competitors[1].distance:
            nearest[i] = (
                competitors[0].trainIdx,
                competitors[0].distance / max(competitors[1].distance, 0.001),
            )
    outputs = []
    origins = np.asarray(positions)
    eligible = [(i, j) for i, (j, _) in nearest.items() if (not mutual or nearest.get(j, (None,))[0] == i)]
    if not eligible:
        return []
    left, right = origins[np.asarray(eligible)].transpose(1, 0, 2)
    checked = set()
    for i, (j, _) in sorted(nearest.items(), key=lambda pair: pair[1][1]):
        if mutual and nearest.get(j, (None,))[0] != i:
            continue
        key = tuple(sorted((i, j)))
        if key in checked:
            continue
        checked.add(key)
        if len(checked) > 160:
            break
        a, b = np.array(positions[i]), np.array(positions[j])
        scale = points[j].size / points[i].size
        if not 0.7 <= scale <= 1.45:
            continue
        angle = np.deg2rad(points[j].angle - points[i].angle)
        linear = scale * np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        offsets = left - a
        separation = np.linalg.norm(offsets, axis=1)
        aligned = (
            (separation >= 7)
            & (separation <= 36)
            & (np.linalg.norm(offsets @ linear.T + b - right, axis=1) <= 1.8)
        )
        if not aligned.any():
            continue
        peer = np.flatnonzero(aligned)[np.argmax(separation[aligned])]
        # Independent locations establish a local similarity transform.
        u = left[peer] - a
        v = right[peer] - b
        real = u @ v / (u @ u)
        imag = (u[0] * v[1] - u[1] * v[0]) / (u @ u)
        linear = np.array([[real, -imag], [imag, real]])
        a = (a + left[peer]) / 2
        b = (b + right[peer]) / 2
        supported = photometric_support(gray, a, b, linear)
        if supported is None:
            continue
        if surround:
            # A compact support claim requires observable context on every side.
            offsets = np.array([[-32, 0], [32, 0], [0, -32], [0, 32]])
            borders = np.concatenate((a + offsets, b + offsets @ linear.T))
            if np.any(borders.min(axis=0) < 14) or np.any(
                borders.max(axis=0) > np.array(gray.shape[::-1]) - 15
            ):
                continue
            if any(photometric_support(gray, a + d, b + linear @ d, linear) is not None for d in offsets):
                continue
        first, second, corr = supported

        def box(p):
            xy = p.min(axis=(0, 1))
            return [*xy.tolist(), *(p.max(axis=(0, 1)) - xy).tolist()]

        candidate = {
            "region_a": box(first),
            "region_b": box(second),
            "a_to_b_affine": np.column_stack((linear, b - linear @ a)).tolist(),
            "support": 2,
            "correspondences": [
                [origins[i].tolist(), origins[j].tolist()],
                [left[peer].tolist(), right[peer].tolist()],
            ],
            "support_method": "MUTUAL_WARPED_PATCH",
            "quadrant_correlations": corr,
            "sample_polygons": [p[[0, 0, -1, -1], [0, -1, -1, 0]].tolist() for p in (first, second)],
        }
        if not any(same_region_pair(candidate, p) for p in outputs):
            outputs.append(candidate)
        if len(outputs) >= 3:
            break
    return outputs
