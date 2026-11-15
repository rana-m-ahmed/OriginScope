from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol


@dataclass(frozen=True)
class ModelInfo:
    model_id: str
    weights_sha256: str
    source_commit: str
    processor_sha256: str
    score_direction: Literal["higher_is_synthetic", "higher_is_authentic"]
    license_id: str


@dataclass(frozen=True)
class ModelResult:
    raw_logit: float
    sigmoid_score: float
    latency_seconds: float
    device: str
    precision: str


class ModelAdapter(Protocol):
    def describe(self) -> ModelInfo: ...
    def predict(self, path: Path) -> ModelResult: ...
