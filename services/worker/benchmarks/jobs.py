"""Resumable, fenced, bounded real-model benchmark worker. Predictions never use fixture adapters."""

import hashlib
import json
import math
import time
from pathlib import Path
from uuid import uuid4

from services.api.app.errors import DomainError
from services.api.app.evidence import authorize_owner_evidence
from services.api.app.model_registry import (
    DINOV3_RUNTIME,
    INFERENCE_RUNTIME,
    dinov3_qualification,
    qualification,
)
from services.worker.processes import ProcessFailure

from .metrics import calculate


def process_one(worker):
    db_layer, settings = worker.database, worker.settings
    now = time.time()
    with db_layer.transaction() as db:
        for row in db.execute(
            "SELECT * FROM benchmark_runs WHERE status='RUNNING' AND lease_until<?", (now,)
        ).fetchall():
            exhausted = row["attempts"] >= settings.max_attempts
            db.execute(
                "UPDATE benchmark_runs SET status=?,reason_code=?,finished_at=? WHERE run_id=?",
                (
                    "FAILED" if exhausted else "QUEUED",
                    "BENCHMARK_RETRY_EXHAUSTED" if exhausted else None,
                    now if exhausted else None,
                    row["run_id"],
                ),
            )
        row = db.execute(
            "SELECT * FROM benchmark_runs WHERE status='QUEUED' ORDER BY created_at LIMIT 1"
        ).fetchone()
        if not row:
            return False
        row, lease = dict(row), str(uuid4())
        db.execute(
            "UPDATE benchmark_runs SET status='RUNNING',attempts=attempts+1,lease_token=?,lease_until=? WHERE run_id=?",
            (lease, now + settings.lease_seconds, row["run_id"]),
        )
    run_id = row["run_id"]

    def fenced(db):
        current = db.execute(
            "SELECT * FROM benchmark_runs WHERE run_id=? AND lease_token=? AND status='RUNNING'",
            (run_id, lease),
        ).fetchone()
        return current if current and current["lease_until"] > time.time() else None

    def finish(status, reason=None, metrics=None):
        with db_layer.transaction() as db:
            current = fenced(db)
            if current:
                if current["cancel_requested"] and status in ("COMPLETED", "PARTIAL"):
                    status = "CANCELLED"
                db.execute(
                    "UPDATE benchmark_runs SET status=?,reason_code=?,metrics=?,finished_at=?,lease_until=NULL WHERE run_id=?",
                    (status, reason, json.dumps(metrics) if metrics else None, time.time(), run_id),
                )

    try:
        spec = json.loads(row["spec"])
        intact = (
            hashlib.sha256(row["spec"].encode()).hexdigest() != row["spec_sha256"]
            or hashlib.sha256(Path(__file__).with_name("metrics.py").read_bytes()).hexdigest()
            != spec["metrics_code_sha256"]
        ) is False
    except (ValueError, KeyError, TypeError):
        intact = False
    if not intact:
        finish("FAILED", "FROZEN_SPEC_OR_CODE_MISMATCH")
        return True
    model_id = spec.get("model_id", "soko-786")
    if model_id == "dinov3l-lora":
        if dinov3_qualification(settings) != spec["model"]:
            finish("FAILED", "MODEL_CONFIGURATION_CHANGED")
            return True
        if spec.get("inference_runtime", DINOV3_RUNTIME) != DINOV3_RUNTIME:
            finish("FAILED", "MODEL_RUNTIME_POLICY_CHANGED")
            return True
    else:
        if qualification(settings) != spec["model"]:
            finish("FAILED", "MODEL_CONFIGURATION_CHANGED")
            return True
        if spec.get("inference_runtime", INFERENCE_RUNTIME) != INFERENCE_RUNTIME:
            finish("FAILED", "MODEL_RUNTIME_POLICY_CHANGED")
            return True
    try:
        if model_id == "dinov3l-lora":
            if getattr(worker, "dinov3", None) is None:
                from services.worker.inference.isolated_dinov3 import IsolatedDINOv3

                worker.dinov3 = IsolatedDINOv3(settings.data_dir / "models/dinov3l-lora")
            detector = worker.dinov3
        else:
            if worker.cf224 is None:
                from services.worker.inference.isolated import IsolatedCF224 as CF224

                worker.cf224 = CF224(settings.data_dir / "models/commfor-224/model.safetensors")
            detector = worker.cf224
        for image in spec["images"]:
            with db_layer.transaction() as db:
                current = fenced(db)
                if not current:
                    return True
                if current["cancel_requested"]:
                    finish_cancel = True
                else:
                    finish_cancel = False
                already_done = db.execute(
                    "SELECT 1 FROM benchmark_predictions WHERE run_id=? AND image_id=?",
                    (run_id, image["image_id"]),
                ).fetchone()
                db.execute(
                    "UPDATE benchmark_runs SET lease_until=? WHERE run_id=?",
                    (time.time() + settings.lease_seconds, run_id),
                )
                db.execute(
                    "INSERT OR REPLACE INTO worker_heartbeats VALUES (?,?)", (worker.worker_id, time.time())
                )
            if finish_cancel:
                finish("CANCELLED")
                return True
            if already_done:
                continue
            prediction = {key: image[key] for key in ("image_id", "sha256", "label", "source", "parent_id")}
            try:
                with db_layer.connect() as db:
                    evidence = authorize_owner_evidence(db, image["evidence_id"], row["owner_id"])
                if evidence["sha256"] != image["sha256"]:
                    raise ValueError("INPUT_IDENTITY_MISMATCH")
                path = worker.store.original(evidence["sha256"])
                with path.open("rb") as handle:
                    if hashlib.file_digest(handle, "sha256").hexdigest() != image["sha256"]:
                        raise ValueError("CHECKSUM_MISMATCH")
                result = detector.predict(path)
                if (
                    not all(
                        math.isfinite(v)
                        for v in (result.raw_logit, result.sigmoid_score, result.latency_seconds)
                    )
                    or not 0 <= result.sigmoid_score <= 1
                    or result.latency_seconds < 0
                ):
                    raise ValueError("INVALID_MODEL_OUTPUT")
                prediction.update(
                    status="COMPLETED",
                    raw_logit=result.raw_logit,
                    sigmoid_score=result.sigmoid_score,
                    latency_seconds=result.latency_seconds,
                )
            except (DomainError, ValueError, OSError):
                prediction.update(status="ERROR", reason_code="INPUT_UNAVAILABLE_OR_INVALID")
            with db_layer.transaction() as db:
                if not fenced(db):
                    return True
                db.execute(
                    "INSERT OR IGNORE INTO benchmark_predictions VALUES (?,?,?)",
                    (run_id, image["image_id"], json.dumps(prediction)),
                )
        with db_layer.connect() as db:
            predictions = [
                json.loads(r[0])
                for r in db.execute(
                    "SELECT payload FROM benchmark_predictions WHERE run_id=? ORDER BY image_id", (run_id,)
                )
            ]
        metrics = calculate(
            predictions,
            spec["task"],
            spec["threshold"],
            seed=spec["bootstrap_seed"],
            replicates=spec["bootstrap_replicates"],
        )
        metrics["expected_images"] = len(spec["images"])
        finish(
            "COMPLETED"
            if all(r["status"] == "COMPLETED" for r in predictions)
            else "PARTIAL"
            if any(r["status"] == "COMPLETED" for r in predictions)
            else "FAILED",
            metrics=metrics,
        )
    except ProcessFailure as exc:
        finish("FAILED", exc.code)
    except Exception:  # noqa: BLE001 -- isolate model/runtime failures without inventing predictions or leaking data
        finish("FAILED", "BENCHMARK_EXECUTION_FAILED")
    return True
