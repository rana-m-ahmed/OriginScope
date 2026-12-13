"""Typed local private-workspace contracts. Capabilities are never returned by read endpoints."""

from typing import Literal

from pydantic import BaseModel, Field, SecretStr


class OwnerInfo(BaseModel):
    owner_id: str
    label: str
    key_expires_at: float


class SessionInfo(BaseModel):
    owner: OwnerInfo
    expires_at: float
    csrf_token: str
    kind: Literal["OWNER", "TEMPORARY"]


class CaseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)


class CaseUpdate(CaseCreate):
    expected_version: int = Field(ge=1)


class CaseAttachment(BaseModel):
    evidence_id: str = Field(min_length=1, max_length=64)
    access_token: SecretStr | None = Field(
        default=None,
        description="Original capability for a new grant; omit when this owner already has live evidence access.",
    )
    retain_days: int = Field(
        ge=1, le=30, description="Explicitly consent to private case retention for 1-30 days."
    )


class NoteCreate(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    evidence_id: str | None = Field(default=None, max_length=64)


class NoteRevision(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    expected_revision: int = Field(ge=1)


class CaseNote(BaseModel):
    note_id: str
    revision: int
    text: str
    evidence_id: str | None
    created_at: float
    kind: Literal["HUMAN_NOTE"] = "HUMAN_NOTE"


class CaseEvidence(BaseModel):
    evidence_id: str
    sha256: str
    media_type: str
    width: int
    height: int
    retain_until: float


class CaseSummary(BaseModel):
    case_id: str
    title: str
    description: str
    version: int
    created_at: float
    updated_at: float


class CaseInfo(CaseSummary):
    evidence: list[CaseEvidence]
    notes: list[CaseNote]


class CaseEvent(BaseModel):
    event_id: int
    action: str
    object_id: str | None
    at: float


class AnalysisSummary(BaseModel):
    analysis_id: str
    evidence_id: str
    status: str
    created_at: float
