"""The API schema is the sole source for generated web contracts."""

from typing import Any, Literal

from pydantic import BaseModel, Field

RunStatus = Literal["QUEUED", "RUNNING", "COMPLETED", "PARTIAL", "FAILED", "CANCELLED"]
StageStatus = Literal["QUEUED", "RUNNING", "COMPLETED", "UNSUPPORTED", "NOT_APPLICABLE", "ERROR", "CANCELLED"]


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
    mode: Literal["quick", "deep"] = "quick"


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


class SourceReference(BaseModel):
    reference_id: str
    title: str
    publisher: str
    year: str
    url: str
    scope: str


class InterpretationPanel(BaseModel):
    label: str
    title: str
    finding_ids: list[str]
    observation: str
    weight: str
    scope: str
    origin_relevance: str
    meaning: str
    alternative_view: str
    example: str
    next_step: str
    reference_ids: list[str]


class CoverageGap(BaseModel):
    method: str
    status: str
    reason: str


class EvidenceReview(BaseModel):
    policy_id: str
    headline: str
    conclusion: str
    conclusion_finding_ids: list[str]
    weighting_rule: str
    completed_methods: int
    requested_methods: int
    panels: list[InterpretationPanel]
    coverage_gaps: list[CoverageGap]
    review_questions: list[str]
    references: list[SourceReference]
    example_scope: str


class OriginVerdict(BaseModel):
    policy_id: str = "origin-verdict-v1"
    code: Literal[
        "PENDING",
        "AI_GENERATION_DECLARED",
        "AI_EDITING_DECLARED",
        "AI_USE_UNVERIFIED",
        "AI_GENERATION_LIKELY",
        "AI_SIGNAL_REVIEW",
        "EVIDENCE_CONFLICT",
        "CAMERA_CAPTURE_DECLARED",
        "INCONCLUSIVE",
    ]
    title: str
    explanation: str
    color: Literal["RED", "AMBER", "BLUE", "GRAY"]
    finding_ids: list[str]
    reference_ids: list[str]
    signer_trust: Literal["TRUSTED_UNDER_POLICY", "UNTRUSTED", "UNASSESSED"] = "UNASSESSED"
    model_decision: Literal["NOT_CALIBRATED", "DEVELOPMENT_OPERATING_POINT"] = "NOT_CALIBRATED"
    detector_band: Literal["STRONG", "ELEVATED", "WEAK", "LOW"] | None = None
    detector_score: float | None = None
    secondary_detector_band: Literal["STRONG", "ELEVATED", "WEAK", "LOW"] | None = None
    secondary_detector_score: float | None = None
    detector_agreement: Literal[
        "BOTH_ELEVATED",
        "BOTH_LOW",
        "PRIMARY_ONLY",
        "SECONDARY_ONLY",
        "SPLIT_SIGNAL",
        "SINGLE_DETECTOR",
        "UNAVAILABLE",
    ] | None = None
    limitations: list[str]


class OriginSummary(BaseModel):
    state: Literal["LIKELY_AI_GENERATED", "POSSIBLY_AI_GENERATED", "CONFLICTING", "UNSURE", "PENDING"]
    title: str
    explanation: str
    next_step: str
    finding_ids: list[str] = Field(default_factory=list)


class EvidenceGroup(BaseModel):
    mechanism: str
    dimensions: list[Literal["CONTENT_ORIGIN", "ACQUISITION_PATH", "MODIFICATION_HISTORY", "PROVENANCE_INTEGRITY"]]
    finding_ids: list[str]


class Assessment(BaseModel):
    policy_id: str = "evidence-separation-v1"
    status: Literal["INSUFFICIENT_EVIDENCE"] = "INSUFFICIENT_EVIDENCE"
    claims: list[Claim]
    limitations: list[str]
    review: EvidenceReview | None = None
    verdict: OriginVerdict | None = None
    origin_summary: OriginSummary | None = None
    evidence_groups: list[EvidenceGroup] = Field(default_factory=list)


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
    status: Literal["QUALIFIED_LOCAL_ASSET", "BLOCKED_EXTERNAL_MODEL", "NOT_TRAINED", "RESEARCH_UNQUALIFIED"]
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


class ProvenanceChecks(BaseModel):
    signature: Literal["VALID", "INVALID", "UNKNOWN"]
    asset_binding: Literal["VALID", "INVALID", "UNKNOWN"]
    timestamp_trust: Literal["TRUSTED", "UNTRUSTED", "UNKNOWN"]
    revocation: Literal["REVOKED", "VERIFIED_GOOD", "UNKNOWN"]
    ingredient_review: Literal["NONE_RECORDED", "REVIEW_REQUIRED"]
    action_coverage: Literal["COMPLETE", "INCOMPLETE"]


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
    checks: ProvenanceChecks | None = None
    remote_fetch: Literal[False] = False
    privacy: str = "Only assertion labels, digital-source types and action names are exposed; names, GPS and raw claims omitted."


class ReportRequest(BaseModel):
    analysis_id: str = Field(min_length=1, max_length=64)
    reviewer_note: str = Field(default="", max_length=2000)
    case_id: str | None = Field(default=None, max_length=64)
    include_case_notes: bool = False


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


class ReaderBox(BaseModel):
    x: float = Field(ge=0, le=1, allow_inf_nan=False)
    y: float = Field(ge=0, le=1, allow_inf_nan=False)
    width: float = Field(gt=0, le=1, allow_inf_nan=False)
    height: float = Field(gt=0, le=1, allow_inf_nan=False)


class ReaderEvidence(BaseModel):
    preview_pair: list[ReaderBox] | None = Field(default=None, min_length=2, max_length=2)
    evidence_key: str
    title: str
    status: str
    tone: Literal["red", "amber", "green", "neutral"]
    observation: str
    interpretation: str
    alternative: str
    finding_ids: list[str]
    reference_ids: list[str]
    methods: list[str]


class ReaderMetric(BaseModel):
    title: str
    value: str
    units: str
    camera: str
    generated: str
    finding_ids: list[str]
    reference_ids: list[str]


class ReaderResponse(BaseModel):
    label: str
    score: float = Field(ge=0, le=1, allow_inf_nan=False)


class ReaderBand(BaseModel):
    label: str
    x: float = Field(ge=0, allow_inf_nan=False)
    y: float = Field(ge=0, allow_inf_nan=False)
    diagonal: float = Field(ge=0, allow_inf_nan=False)


class ReaderRegion(BaseModel):
    label: str
    detail: float = Field(ge=0, allow_inf_nan=False)


class ReaderCoverage(BaseModel):
    width: float = Field(gt=0, allow_inf_nan=False)
    height: float = Field(gt=0, allow_inf_nan=False)
    x: float = Field(ge=0, allow_inf_nan=False)
    y: float = Field(ge=0, allow_inf_nan=False)
    crop_width: float = Field(gt=0, allow_inf_nan=False)
    crop_height: float = Field(gt=0, allow_inf_nan=False)
    fraction: float = Field(gt=0, le=1, allow_inf_nan=False)


class ReaderExhibit(BaseModel):
    exhibit_key: str
    kind: Literal["processing", "coverage", "detail", "regions"]
    title: str
    caption: str
    finding_ids: list[str]
    reference_ids: list[str]
    responses: list[ReaderResponse] = Field(default_factory=list)
    coverage: ReaderCoverage | None = None
    bands: list[ReaderBand] = Field(default_factory=list)
    regions: list[ReaderRegion] | None = None


class ReaderCheck(BaseModel):
    check_key: str
    title: str
    status: StageStatus
    result: str
    reason_code: str | None = None
    finding_ids: list[str] = Field(default_factory=list)
    reference_ids: list[str] = Field(default_factory=list)


class ReadingStep(BaseModel):
    label: str
    value: str


class OriginObservation(BaseModel):
    steps: list[ReadingStep] = Field(default_factory=list)
    direction: Literal["support", "challenge"]
    evidence_keys: list[str] = Field(min_length=1)
    title: str
    observation: str
    meaning: str
    limitation: str
    responses: list[float] = Field(default_factory=list)


class SamplingMap(BaseModel):
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    boxes: list[ReaderBox] = Field(min_length=5, max_length=5)


class OriginReading(BaseModel):
    sampling: SamplingMap | None = None
    scope: str
    observations: list[OriginObservation]


class ReaderDocument(BaseModel):
    reading: OriginReading | None = None
    detector_status: str | None = None
    secondary_detector_status: str | None = None
    decision_policy: str | None = None
    policy: Literal[
        "investigation-reader-v1",
        "investigation-reader-v2",
        "investigation-reader-v3",
        "investigation-reader-v4",
        "investigation-reader-v5",
        "investigation-reader-v6",
        "investigation-reader-v7",
        "investigation-reader-v8",
        "investigation-reader-v9",
        "investigation-reader-v10",
    ] = "investigation-reader-v1"
    title: str
    explanation: str
    tone: Literal["red", "amber", "neutral"]
    trust: str
    next_step: str
    evidence: list[ReaderEvidence]
    exhibits: list[ReaderExhibit]
    checks: list[ReaderCheck] = Field(default_factory=list)
    measurements: list[ReaderMetric]
    limitations: list[str]
    references: list[SourceReference]
    notes: list[str]
    deep_requested: bool


class ReaderImage(BaseModel):
    encoding: Literal["base64-jpeg"]
    sha256: str
    data: str
    scope: str


class ReportReadView(BaseModel):
    case_id: str | None = None
    presentation: Literal["fieldbook", "brief"] | None = None
    report_id: str
    version: int
    created_at: float
    original_sha256: str
    snapshot_sha256: str
    document: ReaderDocument
    display_image: ReaderImage
