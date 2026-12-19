"""Durable intent and analysis queries; execution belongs to services.worker."""

import hashlib
import json
import time
from uuid import uuid4

from services.worker.forensics.container import RECIPE as CONTAINER_RECIPE
from services.worker.forensics.deep_cpu import installed
from services.worker.forensics.engine_cpu import METHODS
from services.worker.forensics.generator_traces import RECIPE as TRACE_RECIPE
from services.worker.forensics.stability import LINEAGE_RECIPE_ID
from services.worker.forensics.technical import EXPOSURE_RECIPE

from .contracts import Analysis, Assessment, Claim, EvidenceReview, Finding, ModelCard
from .errors import DomainError
from .evidence import authorize
from .forensic_policy import snapshot as forensic_snapshot
from .interpretation import evidence_groups, review
from .model_registry import DINOV3_RUNTIME, INFERENCE_RUNTIME, dinov3_qualification, qualification
from .origin_summary import summarize_origin
from .verdict import LEGACY_POLICY_ID, verdict
from .verdict import POLICY_ID as VERDICT_POLICY

STAGES = ("integrity", "container", "metadata", "generator_traces", "c2pa", "technical", "cf224", "dinov3")
CONFIG = {
    "pipeline": "quick-v9",
    "policy": "evidence-separation-v1",
    "stages": STAGES,
    "technical_recipe": EXPOSURE_RECIPE,
    "container_recipe": CONTAINER_RECIPE,
    "generator_traces_recipe": TRACE_RECIPE,
}
CONFIG_SHA = hashlib.sha256(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest()


def models(settings) -> list[ModelCard]:
    pinned = qualification(settings)
    dinov3 = dinov3_qualification(settings)
    return [
        ModelCard(
            model_id="cf-224",
            status="QUALIFIED_LOCAL_ASSET" if pinned else "BLOCKED_EXTERNAL_MODEL",
            source="https://huggingface.co/OwensLab/commfor-model-224",
            reason="CF-224 is the product display name for the unchanged OwensLab commfor-224 checkpoint. "
            + (
                "CPU float32 implementation parity passed; no calibrated origin decision. Worker runtime required."
                if pinned
                else "Enable only after the official checkpoint, processor and golden parity are qualified."
            ),
            weights_sha256=pinned["weights_sha256"] if pinned else None,
            processor_sha256=pinned["processor_sha256"] if pinned else None,
            score_direction=pinned["score_direction"] if pinned else None,
        ),
        ModelCard(
            model_id="fvt-639",
            status="QUALIFIED_LOCAL_ASSET" if dinov3 else "BLOCKED_EXTERNAL_MODEL",
            source="https://huggingface.co/timm/vit_large_patch16_dinov3.lvd1689m",
            reason="FVT-639 is the team-trained DINOv3-L LoRA secondary detector (step 4,687 EMA, 5 native 256 px crops). "
            + (
                "CPU float32 implementation parity passed (NB-9 T2 AUC 0.9874 / T3 AUC 0.9739; triage only, no calibrated cutoff)."
                if dinov3
                else "Enable only after the backbone, adapter safetensors and parity receipt are qualified."
            ),
            weights_sha256=dinov3["weights_sha256"] if dinov3 else None,
            processor_sha256=dinov3["processor_sha256"] if dinov3 else None,
            score_direction=dinov3["score_direction"] if dinov3 else None,
        ),
        ModelCard(
            model_id="universal-fake-detect",
            status="RESEARCH_UNQUALIFIED",
            source="https://github.com/WisconsinAIVision/UniversalFakeDetect",
            reason="Frozen-feature comparator. Requires a pinned runtime, rights review and a held-out test.",
        ),
        ModelCard(
            model_id="editprint",
            status="RESEARCH_UNQUALIFIED",
            source="https://openaccess.thecvf.com/content/CVPR2026/papers/Wu_Editprint_General_Digital_Image_Forensics_via_Editing_Fingerprint_with_Self-Augmentation_CVPR_2026_paper.pdf",
            reason="Research candidate. A compatible, rights-cleared reproducible checkpoint was not verified.",
        ),
        ModelCard(
            model_id="raw-rgb-alignment",
            status="RESEARCH_UNQUALIFIED",
            source="https://openaccess.thecvf.com/content/CVPR2026/papers/Wu_Zero-shot_Detection_of_AI-Generated_Image_via_RAW-RGB_Alignment_CVPR_2026_paper.pdf",
            reason="Research candidate. The required inputs and held-out performance have not been qualified.",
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
        dinov3_pinned = dinov3_qualification(settings)
        diagnostics = {
            name: {"recipe": recipe, "enabled": installed(package, release)}
            for name, (package, release, recipe) in METHODS.items()
        } if mode == "deep" else {}
        config = {
            **CONFIG,
            "model": pinned,
            "cf224_enabled": pinned is not None,
            "dinov3_model": dinov3_pinned,
            "dinov3_enabled": dinov3_pinned is not None,
            "forensics": forensic_snapshot(settings),
            "mode": mode,
            "verdict_policy": VERDICT_POLICY,
            "inference_runtime": INFERENCE_RUNTIME,
            "dinov3_runtime": DINOV3_RUNTIME,
            "stages": list(STAGES) + list(diagnostics) + (["stability"] if mode == "deep" else []),
            "cpu_diagnostics": diagnostics,
            "stability_recipe": LINEAGE_RECIPE_ID if mode == "deep" else None,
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
        config_row = db.execute(
            "SELECT payload FROM analysis_configs WHERE analysis_id=?", (analysis_id,)
        ).fetchone()
    policy = json.loads(config_row[0]).get("verdict_policy", LEGACY_POLICY_ID) if config_row else LEGACY_POLICY_ID
    # Only completed observations become claims; blocked channels cannot become negative findings.
    claims = [Claim(text=f.summary, finding_ids=[f.finding_id]) for f in findings]
    observations = [f.model_dump() for f in findings]
    decision = verdict(observations, row["status"], policy)
    evidence_review = review(observations, stages)
    evidence_review.update(
        headline=decision.title, conclusion=decision.explanation, conclusion_finding_ids=decision.finding_ids
    )
    assessment = Assessment(
        verdict=decision,
        origin_summary=summarize_origin(observations, row["status"], decision.model_dump(), stages),
        claims=claims,
        evidence_groups=evidence_groups(observations),
        limitations=[
            "Image origin remains unverified. Byte identity does not establish camera or scene authenticity.",
            "Unavailable evidence channels provide no positive or negative evidence of AI origin.",
        ],
        review=EvidenceReview.model_validate(evidence_review),
    )
    return Analysis(**dict(row), stages=stages, findings=findings, assessment=assessment)
