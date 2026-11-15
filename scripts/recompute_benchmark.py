"""Recompute exported row metrics in a separate process without API/model services."""

import argparse
import hashlib
import json
from pathlib import Path

from services.worker.benchmarks.metrics import calculate


def recompute(path: Path) -> dict:
    payload = json.loads(path.read_bytes())
    spec, run = payload["spec"], payload["run"]
    if payload.get("schema") != "benchmark-export-v1" or run["status"] not in ("COMPLETED", "PARTIAL"):
        raise ValueError("Only completed or partial benchmark exports can be replayed")
    if hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest() != run["spec_sha256"]:
        raise ValueError("Frozen run specification hash mismatch")
    recipe = Path(__file__).resolve().parents[1] / "services/worker/benchmarks/metrics.py"
    if hashlib.sha256(recipe.read_bytes()).hexdigest() != spec["metrics_code_sha256"]:
        raise ValueError("Metric implementation differs from the frozen run")
    expected = {i["image_id"]: i for i in spec["images"]}
    rows = run["predictions"]
    if len(rows) != len(expected) or {r["image_id"] for r in rows} != set(expected):
        raise ValueError("Missing, duplicate or unexpected prediction identities")
    for row in rows:
        if any(row[k] != expected[row["image_id"]][k] for k in ("sha256", "label", "source", "parent_id")):
            raise ValueError("Prediction identity or label differs from the frozen manifest")
    actual = calculate(
        run["predictions"],
        spec["task"],
        spec["threshold"],
        seed=spec["bootstrap_seed"],
        replicates=spec["bootstrap_replicates"],
    )
    actual["expected_images"] = len(spec["images"])
    if actual != run["metrics"]:
        raise ValueError("Exported metrics do not match row-level recomputation")
    return {
        "status": "RECOMPUTED",
        "run_id": run["run_id"],
        "metrics": actual,
        "scope": "Separate data-path recomputation using the published metric function; not an independent ground-truth or detector validation.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    print(json.dumps(recompute(args.export), indent=2))
