"""Experimental same-image correspondences with bounded geometric verification."""

from collections import defaultdict
from importlib.metadata import version
from math import hypot

from PIL import Image

MAX_SIDE = 1200
MAX_FEATURES = 900
MAX_NATIVE_PATCH_PIXELS = 2_500_000
MAX_NATIVE_PATCH_SIDE = 2000
PATCH_RADIUS = 4
MAX_PATCH_CORNERS = 5000


def outline(points):
    x, y = points.min(axis=0)
    right, bottom = points.max(axis=0)
    return [float(x), float(y), float(right - x), float(bottom - y)]


def unique_support(a, b, transform):
    """One spatial sample per side, retaining the tightest match for duplicates."""
    errors = ((a @ transform[:, :2].T + transform[:, 2] - b) ** 2).sum(axis=1)
    used_a, used_b = set(), set()
    indices = []
    for i in sorted(range(len(a)), key=lambda index: (errors[index], index)):
        src = tuple(round(float(v)) for v in a[i])
        dst = tuple(round(float(v)) for v in b[i])
        if src in used_a or dst in used_b:
            continue
        used_a.add(src)
        used_b.add(dst)
        indices.append(i)
    selection = sorted(indices)
    return a[selection], b[selection]


def distinct_neighbours(candidates, positions):
    """Competing descriptor matches should refer to different positions."""
    distinct = {}
    for match in candidates:
        position = tuple(round(value) for value in positions[match.trainIdx])
        distinct.setdefault(position, match)
    return list(distinct.values())


def patch_clusters(points):
    """Group nearby tile supports even when disjoint copies share a displacement."""
    from itertools import product

    cells = defaultdict(list)
    for x, y in points:
        cells[x // 12, y // 12].append((x, y))
    for origin in sorted(cells):
        if origin not in cells:
            continue
        pending = [origin]
        cluster = cells.pop(origin)
        while pending:
            x, y = pending.pop()
            for neighbour in product(range(x - 1, x + 2), range(y - 1, y + 2)):
                if neighbour in cells:
                    pending.append(neighbour)
                    cluster.extend(cells.pop(neighbour))
        yield cluster


def native_patch_pairs(gray):
    """Verify compact translations using unique, exactly matching native luma patches."""
    import cv2
    import numpy as np

    radius = PATCH_RADIUS
    points = cv2.goodFeaturesToTrack(gray, MAX_PATCH_CORNERS, 0.002, 3, blockSize=3)
    if points is None:
        return []
    points = points.reshape(-1, 2).astype(int)
    height, width = gray.shape
    patches = defaultdict(list)
    for x, y in points:
        if radius <= x < width - radius and radius <= y < height - radius:
            patch = gray[y - radius : y + radius + 1, x - radius : x + radius + 1]
            patches[patch.tobytes()].append((int(x), int(y)))

    translations = defaultdict(list)
    for positions in patches.values():
        if len(positions) != 2:
            continue
        a, b = sorted(positions)
        dx, dy = b[0] - a[0], b[1] - a[1]
        if hypot(dx, dy) >= 24:
            translations[dx, dy].append(a)

    clusters = [
        (dx, dy, cluster)
        for (dx, dy), points in translations.items()
        if len(points) >= 8
        for cluster in patch_clusters(points)
        if len(cluster) >= 8
    ]
    pairs = []
    for dx, dy, points in sorted(clusters, key=lambda row: (-len(row[2]), row[0], row[1])):
        a = np.asarray(points)
        x, y, w, h = outline(a)
        if min(w, h) < 10 or max(w, h) > 120:
            continue
        if len({tuple(cell) for cell in (a - a.min(axis=0)) // 6}) < 5:
            continue
        # Include the measured patch footprints and verify most pixels across their bounding region.
        x, y, w, h = int(x) - radius, int(y) - radius, int(w) + 2 * radius + 1, int(h) + 2 * radius + 1
        if abs(dx) < w and abs(dy) < h:
            continue
        first = gray[y : y + h, x : x + w]
        second = gray[y + dy : y + dy + h, x + dx : x + dx + w]
        if np.mean(first == second) < 0.95:
            continue
        b = a + [dx, dy]
        pairs.append(
            {
                "region_a": [x, y, w, h],
                "region_b": [x + dx, y + dy, w, h],
                "a_to_b_affine": [[1, 0, dx], [0, 1, dy]],
                "support": len(a),
                "correspondences": np.stack((a[:48], b[:48]), axis=1).tolist(),
                "support_method": "EXACT_NATIVE_LUMA_PATCHES",
            }
        )
        if len(pairs) == 3:
            break
    return pairs


def same_region_pair(left, right):
    def overlap(a, b):
        x, y, w, h = a
        u, v, s, t = b
        shared = max(0, min(x + w, u + s) - max(x, u)) * max(0, min(y + h, v + t) - max(y, v))
        return shared >= 0.65 * min(w * h, s * t)

    a, b = left["region_a"], left["region_b"]
    c, d = right["region_a"], right["region_b"]
    return (overlap(a, c) and overlap(b, d)) or (overlap(a, d) and overlap(b, c))


def inspect(path, *, legacy=False, reliability=False):
    import cv2
    import numpy as np

    cv2.setNumThreads(1)
    cv2.setRNGSeed(417)
    with Image.open(path) as image:
        width, height = image.size
        if width * height > 8_000_000:
            raise ValueError("CORRESPONDENCE_PIXEL_BUDGET")
        gray = image.convert("L")
        patch_eligible = (
            reliability
            and width * height <= MAX_NATIVE_PATCH_PIXELS
            and max(width, height) <= MAX_NATIVE_PATCH_SIDE
        )
        native_pairs = native_patch_pairs(np.asarray(gray)) if patch_eligible else []
        gray.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    sx, sy = width / gray.width, height / gray.height
    scale = np.array([sx, sy], dtype=np.float64)
    # Pillow samples through pixel centers during resize. OpenCV points use integer centers.
    offset = np.zeros(2) if legacy else (scale - 1) / 2
    keypoints, descriptors = cv2.SIFT_create(nfeatures=MAX_FEATURES).detectAndCompute(np.asarray(gray), None)
    keypoints = keypoints[:MAX_FEATURES]
    if descriptors is not None:
        descriptors = descriptors[:MAX_FEATURES]
    output = {
        "profile": "RESEARCH_MEASUREMENTS",
        "library": version("opencv-python-headless"),
        "shape": [width, height],
        "analysis_shape": list(gray.size),
        "coordinate_space": "original-encoded-pixels",
        "analysis_to_original_scale": [sx, sy],
        **({} if legacy else {"analysis_to_original_offset": offset.tolist()}),
        "keypoints": len(keypoints),
        "region_pairs": [],
    }
    if reliability:
        output["native_patch_status"] = "MEASURED" if patch_eligible else "UNSUPPORTED_NATIVE_PATCH_SIZE"
        output["limits"] = (
            "The native patch check covers compact near-identical translations. "
            "Small recompressed, rotated, scaled or smooth regions may be missed."
        )
    if descriptors is None or len(descriptors) < 10:
        return finish(output, native_pairs, "INSUFFICIENT_FEATURES")

    positions = [point.pt for point in keypoints]
    separation = max(16, min(gray.size) * 0.03)
    matches = cv2.BFMatcher(cv2.NORM_L2).knnMatch(descriptors, descriptors, k=16 if reliability else 10)
    pairs = set()
    for source, row in enumerate(matches):
        x, y = positions[source]
        candidates = [
            match
            for match in row
            if match.trainIdx != source
            and hypot(x - positions[match.trainIdx][0], y - positions[match.trainIdx][1]) >= separation
        ]
        if reliability:
            candidates = distinct_neighbours(candidates, positions)
        if len(candidates) >= 2 and candidates[0].distance < 0.78 * candidates[1].distance:
            pair = tuple(
                sorted((source, candidates[0].trainIdx), key=lambda index: (positions[index], index))
            )
            pairs.add(pair)

    if len(pairs) < 8:
        return finish(output, native_pairs)
    order = sorted(pairs)
    first = np.asarray([positions[a] for a, _ in order], dtype=np.float32)
    second = np.asarray([positions[b] for _, b in order], dtype=np.float32)
    for _ in range(3):
        if len(first) < 8:
            break
        transform, inlier_mask = cv2.estimateAffinePartial2D(
            first,
            second,
            method=cv2.RANSAC,
            ransacReprojThreshold=2.5,
            maxIters=900,
            confidence=0.995,
            refineIters=10,
        )
        if transform is None:
            break
        inliers = inlier_mask.ravel().astype(bool)
        a, b = first[inliers], second[inliers]
        first, second = first[~inliers], second[~inliers]
        if not legacy:
            a, b = unique_support(a, b, transform)
        if len(a) < 8 or min(np.ptp(region, axis=0).min() for region in (a, b)) < 12:
            continue
        a_original, b_original = a * scale + offset, b * scale + offset
        x0, y0, w0, h0 = outline(a_original)
        x1, y1, w1, h1 = outline(b_original)
        overlap = max(0, min(x0 + w0, x1 + w1) - max(x0, x1)) * max(0, min(y0 + h0, y1 + h1) - max(y0, y1))
        if overlap > 0.15 * min(w0 * h0, w1 * h1):
            continue
        if min(len({tuple(cell) for cell in (p / 12).astype(int)}) for p in (a, b)) < 5:
            continue
        linear = transform[:, :2] * scale[:, None] / scale[None, :]
        translation = transform[:, 2] * scale + offset - linear @ offset
        output["region_pairs"].append(
            {
                "region_a": [x0, y0, w0, h0],
                "region_b": [x1, y1, w1, h1],
                "a_to_b_affine": np.column_stack((linear, translation)).tolist(),
                "support": len(a),
                **({"support_method": "GEOMETRIC_SIFT"} if reliability else {}),
                "correspondences": [
                    [list(map(float, p)), list(map(float, q))]
                    for p, q in zip(a_original[:48], b_original[:48], strict=True)
                ],
            }
        )
    return finish(output, native_pairs)


def finish(output, native_pairs, empty_status="NO_SUPPORTED_CORRESPONDENCES"):
    pairs = output["region_pairs"]
    if len(native_pairs) > 1:
        # One coarse transform can cover two disjoint exact copies with the same displacement.
        pairs[:] = [
            pair for pair in pairs if sum(same_region_pair(pair, candidate) for candidate in native_pairs) < 2
        ]
    for candidate in native_pairs:
        if len(pairs) == 3:
            break
        if not any(same_region_pair(candidate, pair) for pair in pairs):
            pairs.append(candidate)
    return {**output, "status": "REGION_PAIRS_MEASURED" if pairs else empty_status}
