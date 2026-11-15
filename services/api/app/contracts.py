"""The API schema is the sole source for generated web contracts."""

from typing import Any, Literal

from pydantic import BaseModel, Field

RunStatus = Literal["QUEUED", "RUNNING", "COMPLETED", "PARTIAL", "FAILED", "CANCELLED"]
StageStatus = Literal["QUEUED", "RUNNING", "COMPLETED", "UNSUPPORTED", "ERROR", "CANCELLED"]


class Problem(BaseModel):
    code: str
    message: str
    trace_id: str
    retryable: bool = False


class Evidence(BaseModel):
    evidence_id: str
    sha256: str
    size: int
    media_type: str
    width: int
    height: int
    created_at: float
    expires_at: float
    preview_sha256: str


class UploadReceipt(Evidence):
    access_token: str


class AnalysisRequest(BaseModel):
    evidence_id: str = Field(min_length=1, max_length=64)
    mode: Literal["quick"] = "quick"


class Stage(BaseModel):
    name: str
    status: StageStatus
    reason_code: str | None = None
    started_at: float | None = None
    finished_at: float | None = None


class Finding(BaseModel):
    finding_id: str
    analysis_id: str
    evidence_id: str
    channel: str
    claim_type: str
    method_id: str
    method_version: str
    input_original_sha256: str
    method_configuration_sha256: str
    observed_at: float
    summary: str
    value: dict[str, Any]
    limitations: list[str]


class Claim(BaseModel):
    text: str
    finding_ids: list[str]


class Assessment(BaseModel):
    policy_id: str = "evidence-separation-v1"
    status: Literal["INSUFFICIENT_EVIDENCE"] = "INSUFFICIENT_EVIDENCE"
    claims: list[Claim]
    limitations: list[str]


class Analysis(BaseModel):
    analysis_id: str
    evidence_id: str
    original_sha256: str
    config_sha256: str
    created_at: float
    status: RunStatus
    stages: list[Stage]
    findings: list[Finding]
    assessment: Assessment


class ModelCard(BaseModel):
    model_id: str
    status: Literal["QUALIFIED_LOCAL_ASSET", "BLOCKED_EXTERNAL_MODEL", "NOT_TRAINED"]
    source: str | None
    reason: str
    weights_sha256: str | None = None
    processor_sha256: str | None = None
    score_direction: str | None = None


class Health(BaseModel):
    status: str
    storage: str
    worker: str
    model: str


class ProvenanceRecord(BaseModel):
    presence: Literal["ABSENT", "PRESENT", "UNKNOWN"]
    validation: Literal["VALID", "INVALID", "UNSUPPORTED", "ERROR", "NOT_APPLICABLE"]
    trust: Literal["TRUSTED_UNDER_POLICY", "UNTRUSTED", "UNASSESSED"]
    active_manifest: str | None = None
    assertions: list[dict[str, Any]] = []
    ingredients: list[dict[str, Any]] = []
    validation_codes: list[str] = []
    sdk_version: str
    policy_id: str
    anchors_sha256: str
    remote_fetch: Literal[False] = False
    privacy: str = "Only assertion labels, digital-source types and action names are exposed; names, GPS and raw claims omitted."


class ReportRequest(BaseModel):
    analysis_id: str = Field(min_length=1, max_length=64)


class ReportInfo(BaseModel):
    report_id: str
    analysis_id: str
    version: int
    status: Literal["QUEUED", "RUNNING", "READY", "ERROR"]
    created_at: float
    finished_at: float | None = None
    snapshot_sha256: str
    pdf_sha256: str | None = None
    json_sha256: str | None = None
    reason_code: str | None = None
