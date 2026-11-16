"""Durable intent and analysis queries; execution belongs to services.worker."""

import hashlib
import json
import time
from uuid import uuid4

from .contracts import Analysis, Assessment, Claim, EvidenceReview, Finding, ModelCard
from .errors import DomainError
from .evidence import authorize
from .forensic_policy import snapshot as forensic_snapshot
from .interpretation import review
from .model_registry import INFERENCE_RUNTIME, qualification
from .verdict import POLICY_ID as VERDICT_POLICY
from .verdict import verdict

STAGES = ("integrity", "container", "metadata", "c2pa", "technical", "cf224")
CONFIG = {
    "pipeline": "quick-v3",
    "policy": "evidence-separation-v1",
    "stages": STAGES,
    "technical_recipe": "bounded-raster-v1",
}
CONFIG_SHA = hashlib.sha256(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest()


def models(settings) -> list[ModelCard]:
    pinned = qualification(settings)
    return [
        ModelCard(
            model_id="commfor-224",
            status="QUALIFIED_LOCAL_ASSET" if pinned else "BLOCKED_EXTERNAL_MODEL",
            source="https://huggingface.co/OwensLab/commfor-model-224",
            reason="CPU float32 implementation parity passed; no calibrated origin decision. Worker runtime required."
            if pinned
            else "Enable only after official checkpoint, processor and golden parity are qualified.",
            weights_sha256=pinned["weights_sha256"] if pinned else None,
            processor_sha256=pinned["processor_sha256"] if pinned else None,
            score_direction=pinned["score_direction"] if pinned else None,
        ),
        ModelCard(
            model_id="originscope-vit-v1",
            status="NOT_TRAINED",
            source=None,
            reason="No team-trained checkpoint or model card has been supplied.",
        ),
    ]


def create_analysis(
    database, settings, evidence_id: str, token: str, key: str | None, mode: str = "quick"
) -> str:
    with database.transaction() as db:
        evidence = authorize(db, evidence_id, token)
        if key:
            old = db.execute(
                "SELECT analysis_id FROM analyses WHERE evidence_id=? AND idempotency_key=?",
                (evidence_id, key),
            ).fetchone()
            if old:
                previous = json.loads(
                    db.execute(
                        "SELECT payload FROM analysis_configs WHERE analysis_id=?", (old[0],)
                    ).fetchone()[0]
                )
                if previous.get("mode", "quick") != mode:
                    raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different analysis mode.")
                return old[0]
        pending = db.execute("SELECT count(*) FROM jobs WHERE state IN ('QUEUED','RUNNING')").fetchone()[0]
        if pending >= settings.max_pending_jobs:
            raise DomainError(429, "QUEUE_FULL", "The local analysis queue is full. Retry later.", True)
        analysis_id = str(uuid4())
        pinned = qualification(settings)
        config = {
            **CONFIG,
            "model": pinned,
            "cf224_enabled": pinned is not None,
            "forensics": forensic_snapshot(settings),
            "mode": mode,
            "verdict_policy": VERDICT_POLICY,
            "inference_runtime": INFERENCE_RUNTIME,
            "stages": list(STAGES) + (["stability"] if mode == "deep" else []),
            "stability_recipe": "jpeg90-jpeg70-resize75-v1" if mode == "deep" else None,
        }
        config_hash = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
        db.execute(
            "INSERT INTO analyses VALUES (?,?,?,?,?,'QUEUED',0,?)",
            (analysis_id, evidence_id, evidence["sha256"], config_hash, time.time(), key),
        )
        db.execute(
            "INSERT INTO analysis_configs VALUES (?,?)", (analysis_id, json.dumps(config, sort_keys=True))
        )
        for name in config["stages"]:
            db.execute(
                "INSERT INTO stages(analysis_id,name,status) VALUES (?,?,'QUEUED')", (analysis_id, name)
            )
        # Job intent commits in the same transaction as the run. No DB/broker dispatch gap.
        db.execute("INSERT INTO jobs(analysis_id,state) VALUES (?,'QUEUED')", (analysis_id,))
        db.execute(
            "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
            (analysis_id, "ANALYSIS_QUEUED", time.time()),
        )
    return analysis_id


def authorize_analysis(db, analysis_id: str, token: str):
    row = db.execute("SELECT * FROM analyses WHERE analysis_id=?", (analysis_id,)).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Analysis is unavailable.")
    authorize(db, row["evidence_id"], token)
    return row


def get_analysis(database, analysis_id: str, token: str) -> Analysis:
    with database.connect() as db:
        row = authorize_analysis(db, analysis_id, token)
        stages = [
            dict(s)
            for s in db.execute("SELECT * FROM stages WHERE analysis_id=? ORDER BY rowid", (analysis_id,))
        ]
        findings = [
            Finding.model_validate_json(f[0])
            for f in db.execute(
                "SELECT payload FROM findings WHERE analysis_id=? ORDER BY rowid", (analysis_id,)
            )
        ]
    # Only completed observations become claims; blocked channels cannot become negative findings.
    claims = [Claim(text=f.summary, finding_ids=[f.finding_id]) for f in findings]
    decision = verdict([f.model_dump() for f in findings], row["status"])
    evidence_review = review([f.model_dump() for f in findings], stages)
    evidence_review.update(
        headline=decision.title, conclusion=decision.explanation, conclusion_finding_ids=decision.finding_ids
    )
    assessment = Assessment(
        verdict=decision,
        claims=claims,
        limitations=[
            "Image origin remains unverified. Byte identity does not establish camera or scene authenticity.",
            "Unavailable evidence channels provide no positive or negative evidence of AI origin.",
        ],
        review=EvidenceReview.model_validate(evidence_review),
    )
    return Analysis(**dict(row), stages=stages, findings=findings, assessment=assessment)
