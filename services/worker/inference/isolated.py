"""Official adapter proxy: same native model/preprocessing, reusable child and hard execution deadlines."""

import sys

from services.api.app.model_registry import INFERENCE_RUNTIME, MANIFEST

from .input_policy import validate_input
from .isolated_base import IsolatedDetector


class IsolatedCF224(IsolatedDetector):
    def __init__(self, weights):
        super().__init__(
            [sys.executable, "-u", "-m", "services.worker.inference.service", str(weights.resolve())],
            manifest_path=MANIFEST,
            runtime=INFERENCE_RUNTIME,
            validator=validate_input,
        )
