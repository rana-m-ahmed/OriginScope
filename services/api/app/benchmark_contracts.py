from typing import Annotated, Any, Literal

from pydantic import BaseModel, Field, SecretStr

Task = Literal["FULL_SYNTHETIC_ORIGIN_BINARY", "DEPLOYMENT_PERFORMANCE"]
Role = Literal[
    "TRAIN", "DEVELOPMENT", "CALIBRATION", "LOCKED_COMPARATIVE", "FINAL_CONFIRMATION", "QA_FIXTURE"
]


class DatasetImage(BaseModel):
    image_id: str = Field(min_length=1, max_length=100)
    sha256: str = Field(pattern="^[0-9a-f]{64}$")
    format: Literal["JPEG", "PNG", "WEBP"]
    source: str = Field(min_length=1, max_length=160)
    parent_id: str | None = Field(default=None, max_length=160)
    generator: str | None = Field(default=None, max_length=160)
    related_parent_ids: list[Annotated[str, Field(min_length=1, max_length=160)]] = Field(default_factory=list, max_length=16)
    declared_dhash64: str | None = Field(default=None, pattern="^[0-9a-f]{16}$")
    label: Literal[0, 1] | None = None
    role: Role
    evidence_id: str | None = Field(default=None, max_length=64)
    access_token: SecretStr | None = None


class DatasetArchive(BaseModel):
    release: str = Field(min_length=1, max_length=160)
    manifest_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    acquisition: str = Field(min_length=1, max_length=500)
    limitations: list[Annotated[str, Field(min_length=1, max_length=500)]] = Field(default_factory=list, max_length=16)


class DatasetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    task: Task
    source_url: str = Field(
        min_length=1, max_length=1000, description="Reference only; server never fetches this URL."
    )
    license: str = Field(min_length=1, max_length=500)
    rights: Literal["DECLARED_PRIVATE_USE_ALLOWED", "UNKNOWN", "RESTRICTED"]
    ancestry: Literal["UNVERIFIED", "DECLARED_REVIEWED"] = "UNVERIFIED"
    exposure: Literal["DEVELOPMENT_EXPOSED", "DECLARED_UNEXPOSED", "UNKNOWN"] = "UNKNOWN"
    retain_days: int = Field(ge=1, le=30)
    archive: DatasetArchive | None = None
    images: list[DatasetImage] = Field(min_length=1, max_length=10000)


class PreflightIssue(BaseModel):
    code: str
    severity: Literal["BLOCK", "WARNING"]
    detail: str


class DatasetPreflight(BaseModel):
    status: Literal["BLOCKED", "READY_DEVELOPMENT_ONLY"]
    unique_images: int
    manifest_rows: int
    source_count: int
    parent_count: int
    format_label_counts: dict[str, int]
    independence: Literal["UNVERIFIED"] = "UNVERIFIED"
    rights_verification: Literal["USER_DECLARATION_ONLY"] = "USER_DECLARATION_ONLY"
    issues: list[PreflightIssue]


class DatasetInfo(BaseModel):
    dataset_id: str
    name: str
    task: Task
    manifest_sha256: str
    created_at: float
    preflight: DatasetPreflight


class BenchmarkRequest(BaseModel):
    dataset_id: str = Field(min_length=1, max_length=64)
    image_ids: list[str] | None = Field(default=None, min_length=1, max_length=100)
    threshold: float | None = Field(default=None, ge=0, le=1, allow_inf_nan=False)
    model_id: Literal["soko-786", "dinov3l-lora"] = "soko-786"


class BenchmarkPrediction(BaseModel):
    image_id: str
    sha256: str
    label: int | None
    source: str
    parent_id: str | None
    status: Literal["COMPLETED", "ERROR"]
    raw_logit: float | None = None
    sigmoid_score: float | None = None
    latency_seconds: float | None = None
    reason_code: str | None = None


class BenchmarkSummary(BaseModel):
    run_id: str
    dataset_id: str
    model_id: str | None = None
    status: Literal["QUEUED", "RUNNING", "COMPLETED", "PARTIAL", "FAILED", "CANCELLED"]
    spec_sha256: str
    created_at: float
    finished_at: float | None = None
    reason_code: str | None = None


class BenchmarkInfo(BenchmarkSummary):
    metrics: dict[str, Any] | None = None
    predictions: list[BenchmarkPrediction]
