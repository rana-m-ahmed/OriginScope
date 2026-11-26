"""Summarize paired child receipts with the source image as the resampling unit."""

import argparse
import gzip
import json
import math
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np

from scripts.evaluate_forensic_reliability import iou


def div(a, b):
    return a / b if b else None


def wilson(hits, n):
    if not n:
        return None
    p = hits / n
    z = 1.959963984540054
    den = 1 + z * z / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    center = (p + z * z / (2 * n)) / den
    return [max(0, center - half), min(1, center + half)]


def counts(rows, copy):
    if copy:
        keys = (
            "pairs",
            "candidates",
            "localized",
            "duplicates",
            "negative",
            "false_images",
            "false_candidates_on_controls",
            "edited",
            "localized_images",
            "flagged_edited",
            "tp",
            "fp",
            "fn",
        )
        values = [
            (
                len(r["truth"]),
                r["candidates"],
                r["localized"],
                r["duplicate_candidates"],
                not r["truth"],
                not r["truth"] and r["candidates"] > 0,
                r["candidates"] if not r["truth"] else 0,
                bool(r["truth"]),
                r["localized"] > 0,
                bool(r["truth"]) and r["candidates"] > 0,
                r["pixels"]["tp"],
                r["pixels"]["fp"],
                r["pixels"]["fn"],
            )
            for r in rows
        ]
    else:
        keys = (
            "positive",
            "correct",
            "negative",
            "false_controls",
            "known",
            "accepted_known",
            "incorrect_known",
            "wrong_phase_on_shift",
            "inconclusive",
            "unsupported",
        )
        values = []
        for r in rows:
            pos, neg, accept = isinstance(r["truth"], list), r["truth"] == "negative", r["phase"] is not None
            correct = pos and r["phase"] == r["truth"]
            values.append(
                (
                    pos,
                    correct,
                    neg,
                    neg and accept,
                    pos or neg,
                    (pos or neg) and accept,
                    (pos or neg) and accept and not correct,
                    pos and accept and not correct,
                    r["status"] == "INCONCLUSIVE",
                    r["status"] == "UNSUPPORTED",
                )
            )
    return dict(zip(keys, map(sum, zip(*values, strict=True)), strict=True))


def rates(c):
    if "pairs" in c:
        t, p, n = c["tp"], c["fp"], c["fn"]
        return {
            "pair_precision": div(c["localized"], c["candidates"]),
            "pair_recall": div(c["localized"], c["pairs"]),
            "pair_f1": div(2 * c["localized"], c["pairs"] + c["candidates"]),
            "benign_image_fpr": div(c["false_images"], c["negative"]),
            "benign_pairs_per_image": div(c["false_candidates_on_controls"], c["negative"]),
            "edited_image_detection": div(c["flagged_edited"], c["edited"]),
            "edited_image_localization": div(c["localized_images"], c["edited"]),
            "measured_pixel_precision": div(t, t + p),
            "measured_pixel_recall": div(t, t + n),
            "measured_pixel_f1": div(2 * t, 2 * t + p + n),
            "measured_pixel_iou": div(t, t + p + n),
        }
    return {
        "phase_recovery": div(c["correct"], c["positive"]),
        "false_control_rate": div(c["false_controls"], c["negative"]),
        "coverage_known": div(c["accepted_known"], c["known"]),
        "conditional_error": div(c["incorrect_known"], c["accepted_known"]),
    }


def add_regions(rows, root):
    """Assign each annotation at most once and retain IoU of each annotated side."""
    for r in rows:
        if "localized" not in r or not r["localized"]:
            continue
        fn = f"{Path(r['parent']).stem}-copy-{r['case']}-{r['recipe']}.json.gz"
        with gzip.open(root / "raw" / fn) as f:
            pairs = json.load(f)["region_pairs"]
        scores = []
        for p in pairs:
            regions = [p["region_a"], p["region_b"]]
            scores.append(
                [
                    max(
                        (
                            [iou(b, x) for b, x in zip(order, t, strict=True)]
                            for order in permutations(regions)
                        ),
                        key=lambda v: (min(v), sum(v)),
                    )
                    for t in r["truth"]
                ]
            )
        best = max(
            (
                [scores[i][j] for i, j in zip(ii, jj, strict=True) if min(scores[i][j]) >= 0.15]
                for n in range(min(len(pairs), len(r["truth"])) + 1)
                for ii in permutations(range(len(pairs)), n)
                for jj in permutations(range(len(r["truth"])), n)
            ),
            key=lambda v: (len(v), sum(min(pair) for pair in v)),
        )
        assert len(best) == r["localized"]
        r["annotation_side_ious"] = best


def summarize(rows, copy):
    c = counts(rows, copy)
    times = np.array([r["seconds_cpu_rss"] for r in rows])
    timing = dict(
        zip(
            ("wall_s", "cpu_s", "rss_kib"),
            np.percentile(times, [50, 95, 100], axis=0).T.tolist(),
            strict=True,
        )
    )
    result = {"n": len(rows), "counts": c, "rates": rates(c), "cost_p50_p95_max": timing}
    # Only one row per source makes the usual binomial interval appropriate.
    if len(rows) == len({r["parent"] for r in rows}):
        if copy:
            hits = c["localized_images"] if c["edited"] else c["false_images"]
        else:
            hits = c["correct"] if c["positive"] else c["false_controls"] if c["negative"] else None
        if hits is not None:
            result["image_event_wilson95"] = wilson(hits, len(rows))
    if copy:
        paired = [x for r in rows for x in r.get("annotation_side_ious", [])]
        result["matched_annotation_side_mean_iou"] = np.mean(paired, axis=0).tolist() if paired else None
    else:
        result["reasons"] = dict(Counter(r["reason"] for r in rows))
    return result


def paired_stat(first, second):
    gains = sum(b and not a for a, b in zip(first, second, strict=True))
    losses = sum(a and not b for a, b in zip(first, second, strict=True))
    n = gains + losses
    p = min(1, 2 * sum(math.comb(n, k) for k in range(min(gains, losses) + 1)) / 2**n)
    return {"gain_parents": gains, "loss_parents": losses, "exact_two_sided_p": p}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    rows = [json.loads(line) for line in (args.root / "final.jsonl").read_text().splitlines()]
    add_regions(rows, args.root)
    dest = args.destination
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "observations.jsonl.gz").write_bytes(
        gzip.compress(b"".join(json.dumps(r).encode() + b"\n" for r in rows), mtime=0)
    )
    parents = sorted({r["parent"] for r in rows})
    choices = np.random.default_rng(417).integers(0, len(parents), (4000, len(parents)))
    results = {}
    events = {}
    bootstrap = {}
    for recipe in sorted({r["recipe"] for r in rows}):
        group = [r for r in rows if r["recipe"] == recipe]
        copy = "candidates" in group[0]
        part = [[r for r in group if r["parent"] == parent] for parent in parents]
        assert all(len(g) == len(part[0]) for g in part)
        conditions = {
            c: summarize([r for r in group if r["case"] == c], copy)
            for c in sorted({r["case"] for r in group})
        }
        values = [counts(g, copy) for g in part]
        keys = list(values[0])
        matrix = np.array([[v[k] for k in keys] for v in values])
        samples = [rates(dict(zip(keys, row.tolist(), strict=True))) for row in matrix[choices].sum(axis=1)]
        bootstrap[recipe] = samples
        intervals = {
            k: [float(x) for x in np.percentile(nums, [2.5, 97.5])]
            if (nums := [s[k] for s in samples if s[k] is not None])
            else None
            for k in samples[0]
        }
        results[recipe] = {
            "overall": summarize(group, copy),
            "conditions": conditions,
            "source_bootstrap95": intervals,
        }
        events[recipe] = [
            any(
                (r["case"] in ("rotated42", "jpeg42") and r["localized"] > 0)
                if copy
                else isinstance(r["truth"], list) and r["phase"] == r["truth"]
                for r in g
            )
            for g in part
        ]
    paired = {}
    for metric, a, b in (
        ("small_transformed", "geometric-correspondence-v3", "geometric-correspondence-v4"),
        ("prior_grid", "jpeg-coefficients-v4", "jpeg-coefficients-v5"),
    ):
        entry = paired_stat(events[a], events[b])
        delta = {}
        for k in bootstrap[a][0]:
            values = [
                y[k] - x[k]
                for x, y in zip(bootstrap[a], bootstrap[b], strict=True)
                if x[k] is not None and y[k] is not None
            ]
            delta[k] = np.percentile(values, [2.5, 97.5]).tolist() if values else None
        entry["paired_rate_difference_bootstrap95"] = delta
        paired[metric] = entry
    corrected = 0
    for idx, e in enumerate(sorted(paired.values(), key=lambda e: e["exact_two_sided_p"])):
        corrected = max(corrected, min(1, (len(paired) - idx) * e["exact_two_sided_p"]))
        e["holm_two_endpoint_p"] = corrected
    (dest / "statistics.json").write_text(
        json.dumps(
            {
                "parents": len(parents),
                "executions": len(rows),
                "bootstrap_draws": len(choices),
                "seed": 417,
                "recipes": results,
                "paired": paired,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
