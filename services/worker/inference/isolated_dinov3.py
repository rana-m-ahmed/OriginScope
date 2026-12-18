"""Isolated resident proxy for DINOv3-L LoRA with hard deadlines and bounded JSON transport."""

import json
import math
import sys

from services.api.app.model_registry import DINOV3_MANIFEST, DINOV3_RUNTIME
from services.worker.processes import ProcessFailure

from .base import ModelInfo, ModelResult
from .input_policy import validate_native_crop_input
from .resident import ResidentChannel


class IsolatedDINOv3:
    def __init__(self, model_dir):
        self.channel = ResidentChannel(
            [sys.executable, "-u", "-m", "services.worker.inference.dinov3_service", str(model_dir.resolve())],
            startup_timeout=DINOV3_RUNTIME["startup_timeout_seconds"],
            request_timeout=DINOV3_RUNTIME["request_timeout_seconds"],
            max_output=DINOV3_RUNTIME["max_response_bytes"],
        )
        try:
            self.info = ModelInfo(**self.channel.metadata)
            pinned = json.loads(DINOV3_MANIFEST.read_bytes())
            if any(
                getattr(self.info, field) != pinned[field] for field in ModelInfo.__dataclass_fields__
            ):
                raise ValueError("Model identity changed")
        except (TypeError, ValueError, KeyError, OSError) as exc:
            self.close()
            raise ProcessFailure("MODEL_IDENTITY_MISMATCH") from exc

    def describe(self):
        return self.info

    def predict(self, path, *, deadline=None):
        validate_native_crop_input(path)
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
            tail = math.exp(-abs(result.raw_logit))
            expected = 1 / (1 + tail) if result.raw_logit >= 0 else tail / (1 + tail)
            if abs(result.sigmoid_score - expected) > 1e-6:
                raise ValueError("Inconsistent score/logit")
            return result
        except (ValueError, TypeError, OverflowError) as exc:
            self.close()
            raise ProcessFailure("MODEL_INVALID_OUTPUT") from exc

    def close(self):
        self.channel.close()
