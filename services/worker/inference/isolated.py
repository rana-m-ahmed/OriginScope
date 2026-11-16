"""Official adapter proxy: same native model/preprocessing, reusable child and hard execution deadlines."""

import math
import sys

from services.api.app.model_registry import INFERENCE_RUNTIME
from services.worker.processes import ProcessFailure

from .base import ModelInfo, ModelResult
from .resident import ResidentChannel


class IsolatedCF224:
    def __init__(self, weights):
        self.channel = ResidentChannel(
            [sys.executable, "-u", "-m", "services.worker.inference.service", str(weights.resolve())],
            startup_timeout=INFERENCE_RUNTIME["startup_timeout_seconds"],
            request_timeout=INFERENCE_RUNTIME["request_timeout_seconds"],
            max_output=INFERENCE_RUNTIME["max_response_bytes"],
        )
        self.info = ModelInfo(**self.channel.metadata)

    def describe(self):
        return self.info

    def predict(self, path):
        payload = self.channel.request({"operation": "predict", "path": str(path.resolve())})
        try:
            result = ModelResult(**payload)
            if (
                not all(
                    math.isfinite(v) for v in (result.raw_logit, result.sigmoid_score, result.latency_seconds)
                )
                or not 0 <= result.sigmoid_score <= 1
                or result.latency_seconds < 0
                or result.device != "cpu"
                or result.precision != "float32"
            ):
                raise ValueError("Invalid output")
            return result
        except (ValueError, TypeError) as exc:
            self.close()
            raise ProcessFailure("MODEL_INVALID_OUTPUT") from exc

    def close(self):
        self.channel.close()
