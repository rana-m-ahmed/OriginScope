"""Isolated resident proxy for DINOv3-L LoRA with hard deadlines and bounded JSON transport."""

import sys

from services.api.app.model_registry import DINOV3_MANIFEST, DINOV3_RUNTIME

from .input_policy import validate_native_crop_input
from .isolated_base import IsolatedDetector


class IsolatedDINOv3(IsolatedDetector):
    def __init__(self, model_dir):
        super().__init__(
            [sys.executable, "-u", "-m", "services.worker.inference.dinov3_service", str(model_dir.resolve())],
            manifest_path=DINOV3_MANIFEST,
            runtime=DINOV3_RUNTIME,
            validator=validate_native_crop_input,
        )
