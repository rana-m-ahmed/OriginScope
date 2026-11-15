"""Development metrics on unique admitted image rows. No test-informed threshold fitting."""

import math
import random
from collections import defaultdict
from itertools import pairwise


def auc_and_pauc(rows, max_fpr=0.05):
    positives = sum(r["label"] == 1 for r in rows)
    negatives = sum(r["label"] == 0 for r in rows)
    if not positives or not negatives:
        return None, None
    groups = defaultdict(lambda: [0, 0])
    for row in rows:
        groups[row["sigmoid_score"]][row["label"]] += 1
    points, fp, tp = [(0.0, 0.0)], 0, 0
    for score in sorted(groups, reverse=True):
        n, p = groups[score]
        fp, tp = fp + n, tp + p
        points.append((fp / negatives, tp / positives))
    area = partial = 0.0
    for (x0, y0), (x1, y1) in pairwise(points):
        area += (x1 - x0) * (y0 + y1) / 2
        if x0 < max_fpr:
            end = min(x1, max_fpr)
            end_y = y0 + (y1 - y0) * (end - x0) / (x1 - x0) if x1 > x0 else y1
            partial += (end - x0) * (y0 + end_y) / 2
    minimum, maximum = 0.5 * max_fpr**2, max_fpr
    standardized = 0.5 * (1 + (partial - minimum) / (maximum - minimum))
    return area, standardized


def wilson(successes, n):
    if not n:
        return None
    z = 1.959963984540054
    p, denominator = successes / n, 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [max(0.0, center - half), min(1.0, center + half)]


def calculate(rows, task, threshold=None, *, seed=1729, replicates=500):
    completed = [r for r in rows if r["status"] == "COMPLETED"]
    if task not in ("FULL_SYNTHETIC_ORIGIN_BINARY", "DEPLOYMENT_PERFORMANCE"):
        raise ValueError("Unsupported metric task")
    if threshold is not None and (not math.isfinite(threshold) or not 0 <= threshold <= 1):
        raise ValueError("Invalid frozen threshold")
    if any(not math.isfinite(r["sigmoid_score"]) or not 0 <= r["sigmoid_score"] <= 1 for r in completed):
        raise ValueError("Invalid continuous model score")
    if len({r["image_id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate prediction identities")
    if any(r["status"] not in ("COMPLETED", "ERROR") for r in rows):
        raise ValueError("Invalid prediction status")
    if any(
        not math.isfinite(r["latency_seconds"])
        or r["latency_seconds"] < 0
        or not math.isfinite(r["raw_logit"])
        for r in completed
    ):
        raise ValueError("Invalid model logit or timing")
    if not 2 <= replicates <= 10000:
        raise ValueError("Invalid bootstrap replicate count")
    result = {
        "scope": "DEVELOPMENT_ONLY; declared labels/rights; no independent generalization or calibrated probability claim",
        "recipe": "auc-pauc05-group-fpr-v1",
        "eligible_rows": len(rows),
        "completed_images": len(completed),
        "error_images": len(rows) - len(completed),
        "unique_images": len({r["sha256"] for r in completed}),
        "source_count": len({r["source"] for r in completed}),
        "threshold": threshold,
        "threshold_policy": "USER_DECLARED_UNCALIBRATED" if threshold is not None else "NOT_APPLIED",
    }
    latencies = [r["latency_seconds"] for r in completed if r.get("latency_seconds") is not None]
    result["inference_seconds"] = {
        "n": len(latencies),
        "mean": sum(latencies) / len(latencies) if latencies else None,
        "total": sum(latencies),
        "scope": "Measured per-image worker inference incl. native preprocessing; not end-to-end or representative load/p95.",
    }
    if task != "FULL_SYNTHETIC_ORIGIN_BINARY":
        result["classification_metrics"] = "NOT_APPLICABLE_TO_DEPLOYMENT_PERFORMANCE"
        return result
    if any(r.get("label") not in (0, 1) for r in completed):
        raise ValueError("Binary metrics require compatible 0/1 labels")
    if len({r["sha256"] for r in completed}) != len(completed):
        raise ValueError("Duplicate images cannot inflate metric denominators")
    auc, pauc = auc_and_pauc(completed)
    result.update(
        {
            "auroc": auc,
            "standardized_pauc_5pct": pauc,
            "pauc_convention": "McClish standardization, same convention as sklearn roc_auc_score(max_fpr=0.05)",
            "label_convention": "0=authentic, 1=fully synthetic; higher score is synthetic",
            "authentic_n": sum(r["label"] == 0 for r in completed),
            "synthetic_n": sum(r["label"] == 1 for r in completed),
        }
    )
    if threshold is None:
        result["threshold_metrics"] = "NOT_COMPUTED_WITHOUT_FROZEN_THRESHOLD"
        return result
    authentic = [r for r in completed if r["label"] == 0]
    synthetic = [r for r in completed if r["label"] == 1]
    fp = sum(r["sigmoid_score"] >= threshold for r in authentic)
    tp = sum(r["sigmoid_score"] >= threshold for r in synthetic)
    result.update(
        {
            "authentic_false_positives": fp,
            "synthetic_true_positives": tp,
            "authentic_fpr": fp / len(authentic) if authentic else None,
            "synthetic_recall": tp / len(synthetic) if synthetic else None,
            "authentic_fpr_wilson_95": wilson(fp, len(authentic)),
            "wilson_assumption": "Image-level Bernoulli descriptive interval; dependence may invalidate nominal coverage.",
            "sample_warning": "INSUFFICIENT_N"
            if min(len(authentic), len(synthetic)) < 30
            else "SOURCE_DEPENDENCE_REQUIRES_REVIEW",
        }
    )
    groups = defaultdict(list)
    for row in authentic:
        groups[row.get("parent_id") or row["source"]].append(row)
    result["authentic_parent_groups"] = len(groups)
    if len(groups) >= 2:
        rng, keys, values = random.Random(seed), sorted(groups), []
        for _ in range(replicates):
            sample = [row for key in rng.choices(keys, k=len(keys)) for row in groups[key]]
            values.append(sum(r["sigmoid_score"] >= threshold for r in sample) / len(sample))
        values.sort()
        result["authentic_fpr_parent_bootstrap_95"] = [
            values[int(0.025 * (replicates - 1))],
            values[int(0.975 * (replicates - 1))],
        ]
    else:
        result["authentic_fpr_parent_bootstrap_95"] = None
    strata = {}
    for source in sorted({r["source"] for r in completed}):
        group = [r for r in completed if r["source"] == source]
        a, s = [r for r in group if r["label"] == 0], [r for r in group if r["label"] == 1]
        strata[source] = {
            "n": len(group),
            "authentic_n": len(a),
            "synthetic_n": len(s),
            "authentic_fpr": sum(r["sigmoid_score"] >= threshold for r in a) / len(a) if a else None,
            "synthetic_recall": sum(r["sigmoid_score"] >= threshold for r in s) / len(s) if s else None,
        }
    result["per_source"] = strata
    return result
