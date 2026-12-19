"""Shared validated proxy logic for isolated resident detector child processes."""

import json
import math
from pathlib import Path

from services.worker.processes import ProcessFailure

from .base import ModelInfo, ModelResult
from .resident import ResidentChannel


def validate_model_result(payload: dict) -> ModelResult:
    """Validate child response types, finiteness, device/precision, and logit-sigmoid consistency."""
    result = ModelResult(**payload)
    if (
        not all(
            type(v) in (int, float) and math.isfinite(v)
            for v in (result.raw_logit, result.sigmoid_score, result.latency_seconds)
        )
        or not 0 <= result.sigmoid_score <= 1
        or result.latency_seconds < 0
        or result.device != "cpu"
        or result.precision != "float32"
    ):
        raise ValueError("Invalid output")
    # Stable sigmoid across both tails; reject valid-looking scores paired with a mismatched logit.
    tail = math.exp(-abs(result.raw_logit))
    expected = 1 / (1 + tail) if result.raw_logit >= 0 else tail / (1 + tail)
    if abs(result.sigmoid_score - expected) > 1e-6:
        raise ValueError("Inconsistent score/logit")
    return result


class IsolatedDetector:
    def __init__(
        self,
        command: list[str],
        *,
        manifest_path: Path,
        runtime: dict,
        validator,
    ):
        self._validator = validator
        self.channel = ResidentChannel(
            command,
            startup_timeout=runtime["startup_timeout_seconds"],
            request_timeout=runtime["request_timeout_seconds"],
            max_output=runtime["max_response_bytes"],
        )
        try:
            self.info = ModelInfo(**self.channel.metadata)
            pinned = json.loads(manifest_path.read_bytes())
            if any(
                getattr(self.info, field) != pinned[field] for field in ModelInfo.__dataclass_fields__
            ):
                raise ValueError("Model identity changed")
        except (TypeError, ValueError, KeyError, OSError) as exc:
            self.close()
            raise ProcessFailure("MODEL_IDENTITY_MISMATCH") from exc

    def describe(self) -> ModelInfo:
        return self.info

    def predict(self, path: Path, *, deadline=None) -> ModelResult:
        self._validator(path)
        request = {"operation": "predict", "path": str(path.resolve())}
        payload = (
            self.channel.request(request)
            if deadline is None
            else self.channel.request(request, deadline=deadline)
        )
        if self.channel.metadata != vars(self.info):
            self.close()
            raise ProcessFailure("MODEL_IDENTITY_MISMATCH")
        try:
            return validate_model_result(payload)
        except (ValueError, TypeError, OverflowError) as exc:
            self.close()
            raise ProcessFailure("MODEL_INVALID_OUTPUT") from exc

    def close(self) -> None:
        self.channel.close()
