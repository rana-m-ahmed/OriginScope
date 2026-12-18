"""Offline qualification for DINOv3-L LoRA against the aigi_train reference implementation.

No fixture is labeled camera-authentic or synthetic. This measures implementation parity only
between OriginScope's safetensors-only DINOv3LoRA adapter and aigi_train.model.Detector +
aigi_train.evaluate native-resolution 5-crop evaluation with EMA weights.
"""

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import timm
import torch
import torchvision
from PIL import Image

from services.api.app.config import Settings
from services.worker.inference.dinov3_lora import MANIFEST_PATH, DINOv3LoRA, preprocess_native_crops

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_AIGI_ROOT = Path(r"C:\Users\ranam\Downloads\aigi-ingest-v2\aigi-ingest")
DEFAULT_CHECKPOINT = DEFAULT_AIGI_ROOT / "runs" / "dinov3l-lora" / "store" / "ckpt-00004687.pt"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--aigi-root", type=Path, default=DEFAULT_AIGI_ROOT)
    parser.add_argument("--checkpoint", type=Path, default=DEFAULT_CHECKPOINT)
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert hashlib.sha256((ROOT / manifest["adapter_path"]).read_bytes()).hexdigest() == manifest["adapter_sha256"]

    settings = Settings()
    model_dir = settings.data_dir / "models" / "dinov3l-lora"

    start = time.perf_counter()
    adapter = DINOv3LoRA(model_dir)
    load_seconds = time.perf_counter() - start

    sys.path.insert(0, str(args.aigi_root))
    from aigi_ingest.config import GateCfg
    from aigi_ingest.gates import decode_normalize
    from aigi_train.config import TrainConfig
    from aigi_train.evaluate import crops_of
    from aigi_train.model import Detector, set_fp32_level

    ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    cfg = TrainConfig.from_dict(json.loads(ckpt["cfg"]))
    cfg.model.pretrained = False
    cfg.model.grad_checkpointing = False
    from safetensors.torch import load_file

    backbone_state = load_file(str(model_dir / "backbone.safetensors"), device="cpu")
    orig_create = timm.create_model

    def offline_create(*cargs, **ckwargs):
        ckwargs["pretrained"] = False
        model = orig_create(*cargs, **ckwargs)
        model.load_state_dict(backbone_state, strict=True)
        return model

    timm.create_model = offline_create
    try:
        reference = Detector(cfg.model)
    finally:
        timm.create_model = orig_create
    reference.load_trainable(ckpt["ema"])
    set_fp32_level(reference.backbone, int(ckpt.get("fp32_level", 0)))
    reference.eval()

    fixtures = model_dir / "parity-fixtures"
    fixtures.mkdir(exist_ok=True)
    rows = []
    for index, (width, height) in enumerate([(640, 512), (256, 384), (192, 160)]):
        pixels = bytes((x * 17 + x // 11 + index * 29) % 256 for x in range(width * height * 3))
        image = Image.frombytes("RGB", (width, height), pixels)
        exif = Image.Exif()
        exif[274] = 6 if index == 1 else 1
        path = fixtures / f"qa-{index}.jpg"
        image.save(path, quality=91, exif=exif)

        raw = path.read_bytes()
        arr, _ = decode_normalize(raw, GateCfg(max_pixels=30_000_000), strict_alpha=False)
        native_crops = crops_of(arr, cfg.model.img_size, cfg.eval.crops)
        native_tensor = torch.from_numpy(np.ascontiguousarray(native_crops)).permute(0, 3, 1, 2).contiguous()
        ours = preprocess_native_crops(path, size=cfg.model.img_size, k=cfg.eval.crops)
        tensor_error = float((native_tensor.float() - ours.float()).abs().max())

        with torch.inference_mode():
            native_logit = float(reference(native_tensor).float().mean().item())
        result = adapter.predict(path)
        error = abs(native_logit - result.raw_logit)
        assert tensor_error == 0.0, tensor_error
        assert error <= 1e-5, error
        rows.append(
            {
                "fixture_sha256": hashlib.sha256(raw).hexdigest(),
                "fixture": path.name,
                "crops_evaluated": int(native_tensor.shape[0]),
                "reference_raw_logit": native_logit,
                "adapter_raw_logit": result.raw_logit,
                "sigmoid_score": result.sigmoid_score,
                "tensor_max_abs_error": tensor_error,
                "logit_abs_error": error,
                "latency_seconds": result.latency_seconds,
            }
        )

    receipt = {
        "status": "PARITY_PASSED",
        "manifest_sha256": hashlib.sha256(MANIFEST_PATH.read_bytes()).hexdigest(),
        "max_abs_logit_difference": max(row["logit_abs_error"] for row in rows),
        "rows": rows,
        "model_load_seconds": load_seconds,
        "device": "cpu",
        "precision": "float32",
        "torch": torch.__version__,
        "torchvision": torchvision.__version__,
        "timm": timm.__version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "threads": torch.get_num_threads(),
        "fixture_scope": "implementation QA, not accuracy or calibration",
    }
    (model_dir / "qualification.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    (ROOT / "docs/implementation_reports/dinov3l-parity.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
