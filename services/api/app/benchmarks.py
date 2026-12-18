"""Owner-scoped immutable dataset manifests and frozen development-only evaluation intent."""

import hashlib
import json
import time
from pathlib import Path
from uuid import uuid4

from .benchmark_contracts import BenchmarkInfo, DatasetInfo, DatasetPreflight
from .benchmark_preflight import preflight
from .cases import recalculate_retention
from .errors import DomainError
from .evidence import authorize, authorize_owner_evidence
from .model_registry import DINOV3_RUNTIME, INFERENCE_RUNTIME, dinov3_qualification, qualification
from .owners import require_owner


def authorized_dataset(db, dataset_id, owner_id, *, summary=False):
    require_owner(db, owner_id)
    columns = (
        "dataset_id,name,manifest_sha256,created_at,preflight,json_extract(manifest,'$.task') AS task"
        if summary
        else "*"
    )
    row = db.execute(
        f"SELECT {columns} FROM benchmark_datasets WHERE dataset_id=? AND owner_id=?", (dataset_id, owner_id)
    ).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Dataset is unavailable.")
    return row


def dataset_info(database, dataset_id, owner_id):
    with database.connect() as db:
        row = authorized_dataset(db, dataset_id, owner_id, summary=True)
        return DatasetInfo(
            **{
                **dict(row),
                "preflight": DatasetPreflight.model_validate_json(row["preflight"]),
            }
        )


def register_dataset(database, owner_id, body, key):
    # Drop all raw evidence capabilities before persistence, hashing, logging or export.
    manifest = body.model_dump(exclude={"images": {"__all__": {"access_token"}}})
    # Preserve the serialized shape and idempotency hashes for existing callers.
    if manifest["archive"] is None:
        manifest.pop("archive")
    for image in manifest["images"]:
        for field in ("related_parent_ids", "declared_dhash64"):
            if not image[field]:
                image.pop(field)
    payload = json.dumps(manifest, sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    checked = preflight(manifest)
    with database.transaction() as db:
        require_owner(db, owner_id)
        if key and (
            old := db.execute(
                "SELECT * FROM benchmark_datasets WHERE owner_id=? AND idempotency_key=?", (owner_id, key)
            ).fetchone()
        ):
            if old["manifest_sha256"] != digest:
                raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different manifest.")
            return old["dataset_id"]
        if (
            db.execute("SELECT count(*) FROM benchmark_datasets WHERE owner_id=?", (owner_id,)).fetchone()[0]
            >= 100
        ):
            raise DomainError(
                429, "DATASET_LIMIT", "Private local mode supports at most 100 datasets per owner."
            )
        grants = []
        for image in body.images:
            if image.evidence_id:
                row = (
                    authorize(db, image.evidence_id, image.access_token.get_secret_value(), allow_owner=False)
                    if image.access_token
                    else authorize_owner_evidence(db, image.evidence_id, owner_id)
                )
                if (
                    row["sha256"] != image.sha256
                    or row["media_type"]
                    != {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}[image.format]
                ):
                    raise DomainError(
                        409,
                        "MANIFEST_CONTENT_MISMATCH",
                        "Manifest digest/format differs from authorized original bytes.",
                    )
                grants.append(row["evidence_id"])
        dataset_id, now = str(uuid4()), time.time()
        db.execute(
            "INSERT INTO benchmark_datasets VALUES (?,?,?,?,?,?,?,?)",
            (dataset_id, owner_id, body.name, digest, payload, checked.model_dump_json(), now, key),
        )
        for evidence_id in set(grants):
            db.execute(
                "INSERT INTO dataset_evidence VALUES (?,?,?)",
                (dataset_id, evidence_id, now + body.retain_days * 86400),
            )
        recalculate_retention(db)
        return dataset_id


def create_run(database, settings, owner_id, body, key):
    with database.transaction() as db:
        dataset = authorized_dataset(db, body.dataset_id, owner_id)
        if key and (
            old := db.execute(
                "SELECT * FROM benchmark_runs WHERE owner_id=? AND idempotency_key=?", (owner_id, key)
            ).fetchone()
        ):
            spec = json.loads(old["spec"])
            if spec["request"] != body.model_dump():
                raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different benchmark request.")
            return old["run_id"]
        manifest = json.loads(dataset["manifest"])
        if preflight(manifest).status == "BLOCKED":
            raise DomainError(
                409, "DATASET_NOT_ADMITTED", "Resolve manifest preflight blockers before evaluation."
            )
        images = manifest["images"]
        if body.image_ids:
            wanted = set(body.image_ids)
            if len(wanted) != len(body.image_ids) or not wanted <= {i["image_id"] for i in images}:
                raise DomainError(422, "INVALID_SELECTION", "Select unique image IDs from this dataset.")
            images = [i for i in images if i["image_id"] in wanted]
        if len(images) > 100:
            raise DomainError(
                422,
                "EXPLICIT_SUBSET_REQUIRED",
                "Select at most 100 exact image IDs; no first-N sampling is performed.",
            )
        selected_manifest = {**manifest, "images": images}
        if preflight(selected_manifest).status == "BLOCKED":
            raise DomainError(
                409, "SUBSET_NOT_ADMITTED", "The selected subset fails task/label/group preflight."
            )
        for image in images:
            if not image.get("evidence_id"):
                raise DomainError(
                    409,
                    "EVIDENCE_BYTES_UNAVAILABLE",
                    "Manifest-only rows cannot be inferred; attach authorized original bytes first.",
                )
            evidence = authorize_owner_evidence(db, image["evidence_id"], owner_id)
            if evidence["sha256"] != image["sha256"]:
                raise DomainError(
                    409, "MANIFEST_CONTENT_MISMATCH", "Original identity changed since registration."
                )
        if body.model_id == "dinov3l-lora":
            model = dinov3_qualification(settings)
            runtime = DINOV3_RUNTIME
        else:
            model = qualification(settings)
            runtime = INFERENCE_RUNTIME
        if not model:
            raise DomainError(
                409, "MODEL_NOT_QUALIFIED", "A locally qualified checkpoint is required for the selected model."
            )
        pending = db.execute(
            "SELECT count(*) FROM benchmark_runs WHERE status IN ('QUEUED','RUNNING')"
        ).fetchone()[0]
        if pending >= settings.max_pending_jobs:
            raise DomainError(429, "QUEUE_FULL", "Benchmark queue is full.", True)
        spec = {
            "schema": "benchmark-spec-v1",
            "request": body.model_dump(),
            "dataset_id": body.dataset_id,
            "manifest_sha256": dataset["manifest_sha256"],
            "task": manifest["task"],
            "images": sorted(images, key=lambda i: i["image_id"]),
            "model_id": body.model_id,
            "model": model,
            "threshold": body.threshold,
            "threshold_policy": "USER_DECLARED_UNCALIBRATED" if body.threshold is not None else "NOT_APPLIED",
            "scope": "DEVELOPMENT_ONLY; user-declared rights/labels; ancestry UNVERIFIED",
            "device": "cpu",
            "precision": "float32",
            "inference_runtime": runtime,
            "metrics_recipe": "auc-pauc05-group-fpr-v1",
            "bootstrap_seed": 1729,
            "bootstrap_replicates": 500,
            "metrics_code_sha256": hashlib.sha256(
                (Path(__file__).resolve().parents[2] / "worker/benchmarks/metrics.py").read_bytes()
            ).hexdigest(),
        }
        payload = json.dumps(spec, sort_keys=True)
        run_id, now = str(uuid4()), time.time()
        db.execute(
            "INSERT INTO benchmark_runs(run_id,dataset_id,owner_id,status,spec_sha256,spec,created_at,idempotency_key) VALUES (?,?,?,'QUEUED',?,?,?,?)",
            (
                run_id,
                body.dataset_id,
                owner_id,
                hashlib.sha256(payload.encode()).hexdigest(),
                payload,
                now,
                key,
            ),
        )
        return run_id


def authorized_run(db, run_id, owner_id):
    require_owner(db, owner_id)
    row = db.execute(
        "SELECT * FROM benchmark_runs WHERE run_id=? AND owner_id=?", (run_id, owner_id)
    ).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Benchmark run is unavailable.")
    return row


def run_info(database, run_id, owner_id):
    with database.connect() as db:
        row = dict(authorized_run(db, run_id, owner_id))
        row["metrics"] = json.loads(row["metrics"]) if row["metrics"] else None
        spec = json.loads(row["spec"]) if row.get("spec") else {}
        row["model_id"] = spec.get("model_id", "soko-786")
        predictions = [
            json.loads(r[0])
            for r in db.execute(
                "SELECT payload FROM benchmark_predictions WHERE run_id=? ORDER BY image_id", (run_id,)
            )
        ]
    return BenchmarkInfo(**row, predictions=predictions)
