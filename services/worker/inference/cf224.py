"""Audited reconstruction of official ViTClassifier and test preprocessing, with strict full-state load.

No base pretrained download: the official task checkpoint replaces every parameter.
The orientation policy matches upstream: encoded raster, RGB, no EXIF transpose.
The preview uses EXIF transpose separately and is never the inference input.
"""

import hashlib
import importlib.metadata
import json
import math
import time
from pathlib import Path

from .base import ModelInfo, ModelResult

ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = ROOT / "ml" / "cf224-manifest.json"


def manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def preprocess(image):
    from torchvision import transforms

    return transforms.Compose(
        [
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )(image.convert("RGB"))


class CF224:
    def __init__(self, weights: Path):
        import timm
        import torch
        from safetensors.torch import load_file

        self.info = manifest()
        for package, expected in self.info["runtime"].items():
            actual = importlib.metadata.version(package)
            if actual != expected and not (package == "torchvision" and actual == f"{expected}+cpu"):
                raise ValueError("MODEL_RUNTIME_NOT_QUALIFIED")
        with weights.open("rb") as handle:
            actual = hashlib.file_digest(handle, "sha256").hexdigest()
        if actual != self.info["weights_sha256"]:
            raise ValueError("MODEL_CHECKSUM_MISMATCH")
        torch.set_num_threads(2)
        self.model = timm.create_model(
            "vit_small_patch16_224.augreg_in21k_ft_in1k", pretrained=False, num_classes=1
        )
        state = load_file(str(weights), device="cpu")
        if not all(key.startswith("vit.") for key in state):
            raise ValueError("MODEL_STATE_PREFIX_MISMATCH")
        self.model.load_state_dict(
            {key.removeprefix("vit."): value for key, value in state.items()}, strict=True
        )
        self.model.eval()

    def describe(self) -> ModelInfo:
        return ModelInfo(**{key: self.info[key] for key in ModelInfo.__dataclass_fields__})

    def predict(self, path: Path) -> ModelResult:
        import torch
        from PIL import Image

        start = time.perf_counter()
        with Image.open(path) as image:
            tensor = preprocess(image).unsqueeze(0)
        with torch.inference_mode():
            output = self.model(tensor)
            raw = float(output.item())
            score = float(torch.sigmoid(output).item())
        if not math.isfinite(raw) or not math.isfinite(score):
            raise ValueError("MODEL_NONFINITE_OUTPUT")
        return ModelResult(
            raw_logit=raw,
            sigmoid_score=score,
            latency_seconds=time.perf_counter() - start,
            device="cpu",
            precision="float32",
        )
