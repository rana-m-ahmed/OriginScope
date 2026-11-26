"""Bounded displacement-field comparators on a 4-pixel lattice, for offline experiments."""

import cv2
import numpy as np


def descriptors(rgb, side, family):
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    if family == "rgb":
        smooth = cv2.blur(rgb.astype(np.float32) / 255, (3, 3))
        return np.concatenate(
            [
                np.roll(smooth, (y, x), (0, 1))[::4, ::4]
                for y in (-side // 3, 0, side // 3)
                for x in (-side // 3, 0, side // 3)
            ],
            axis=2,
        )
    yy, xx = np.mgrid[:side, :side] - (side - 1) / 2
    channels = []
    if family == "dct":
        for u, v in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (0, 2), (2, 1), (1, 2)):
            kernel = np.cos(np.pi * (xx + side / 2) * u / side) * np.cos(np.pi * (yy + side / 2) * v / side)
            channels.append(cv2.filter2D(gray, -1, kernel / side**2)[::4, ::4])
    else:
        radius = np.hypot(xx, yy) / (side / 2)
        theta = np.arctan2(yy, xx)
        for n, m, radial in [
            (0, 0, 1 + 0 * radius),
            (1, 1, radius),
            (2, 0, 2 * radius**2 - 1),
            (2, 2, radius**2),
            (3, 1, 3 * radius**3 - 2 * radius),
            (3, 3, radius**3),
        ]:
            basis = radial * (radius <= 1) * (n + 1) / side**2
            re = cv2.filter2D(gray, -1, basis * np.cos(m * theta))
            im = cv2.filter2D(gray, -1, basis * np.sin(m * theta))
            channels.append(np.hypot(re, im)[::4, ::4])
    return np.stack(channels, axis=-1)


def field(rgb, family="rgb", side=16, affine=False):
    feats = descriptors(rgb, side, family)
    h, w = feats.shape[:2]
    y, x = np.indices((h, w))
    rng = np.random.default_rng(417)
    dest = np.stack((rng.integers(h, size=y.shape), rng.integers(w, size=y.shape)), axis=-1)
    current = np.stack((y, x), axis=-1)
    best = np.full((h, w), np.inf)

    def consider(proposal):
        b, a = proposal.transpose(2, 0, 1)
        valid = (
            (b >= side // 8)
            & (a >= side // 8)
            & (b < h - side // 8)
            & (a < w - side // 8)
            & ((b - y) ** 2 + (a - x) ** 2 >= 8**2)
        )
        score = np.square(feats - feats[b.clip(0, h - 1), a.clip(0, w - 1)]).mean(axis=2)
        use = valid & (score < best)
        best[use] = score[use]
        dest[use] = proposal[use]

    consider(dest.copy())
    for iteration in range(4):
        direction = (-1) ** iteration
        for axis in (0, 1):
            delta = dest - current
            neighbour = np.roll(delta, direction, axis)
            consider(current + neighbour)
            if affine:
                consider(current + 2 * neighbour - np.roll(delta, 2 * direction, axis))
        for radius in (max(h, w), 16, 4, 1):
            consider(dest + rng.integers(-radius, radius + 1, size=dest.shape))
    displacement = dest - current
    reverse = dest[dest[:, :, 0], dest[:, :, 1]]
    consistent = np.linalg.norm(reverse - current, axis=-1) <= 1.5
    smooth = np.zeros((h, w), np.uint8)
    for axis in (0, 1):
        for step in (-1, 1):
            smooth += np.linalg.norm(displacement - np.roll(displacement, step, axis), axis=-1) <= 1.5
    mask = (consistent & (smooth >= 3) & np.isfinite(best)).astype(np.uint8)
    border = side // 4
    mask[:border] = mask[-border:] = mask[:, :border] = mask[:, -border:] = 0
    _n, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    output = []
    for i in np.argsort(-stats[1:, 4]) + 1:
        if stats[i, 4] < 8:
            break
        ys, xs = np.where(labels == i)
        area = np.stack((xs, ys), axis=1) * 4
        other = dest[ys, xs, ::-1] * 4
        if tuple(area.mean(axis=0)) > tuple(other.mean(axis=0)):
            continue
        regions = []
        for pts in (area, other):
            xy = pts.min(axis=0)
            wh = np.ptp(pts, axis=0) + 4
            regions.append([*xy.tolist(), *wh.tolist()])
        output.append({"region_a": regions[0], "region_b": regions[1], "support": len(ys)})
        if len(output) == 3:
            break
    return output
