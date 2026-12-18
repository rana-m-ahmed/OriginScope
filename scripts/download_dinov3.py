"""Prepare verified local safetensors assets for DINOv3-L LoRA (backbone + trained EMA adapter)."""

import argparse
import hashlib
import json
import os
import tempfile
import urllib.request
from pathlib import Path

import torch
from safetensors.torch import save_file

from services.api.app.config import Settings

DEFAULT_CHECKPOINT = Path(
    r"C:\Users\ranam\Downloads\aigi-ingest-v2\aigi-ingest\runs\dinov3l-lora\store\ckpt-00004687.pt"
)
MANIFEST_PATH = Path("ml/dinov3l-manifest.json")


def _file_sha256(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def ensure_adapter(ckpt_path: Path, model_dir: Path, expected_ckpt_sha: str, expected_adapter_sha: str) -> None:
    destination = model_dir / "adapter.safetensors"
    if destination.exists() and _file_sha256(destination) == expected_adapter_sha:
        print("Pinned DINOv3-L LoRA adapter.safetensors already present and verified.")
        return
    if not ckpt_path.is_file():
        raise SystemExit(f"Checkpoint not found: {ckpt_path}")
    if _file_sha256(ckpt_path) != expected_ckpt_sha:
        raise SystemExit("Source checkpoint SHA-256 differs from pinned manifest.")
    checkpoint = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    ema = {k: v.detach().cpu().contiguous() for k, v in checkpoint["ema"].items()}
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=model_dir, prefix="adapter-", suffix=".partial", delete=False) as tmp:
            temporary = Path(tmp.name)
        save_file(ema, str(temporary))
        if _file_sha256(temporary) != expected_adapter_sha:
            raise SystemExit("Extracted adapter.safetensors SHA-256 differs from pinned manifest.")
        os.replace(temporary, destination)
        print("DINOv3-L LoRA adapter.safetensors extracted and SHA-256 verified.")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def ensure_backbone(model_dir: Path, manifest: dict) -> None:
    destination = model_dir / "backbone.safetensors"
    expected_sha = manifest["backbone_sha256"]
    if destination.exists() and _file_sha256(destination) == expected_sha:
        print("Pinned DINOv3-L backbone.safetensors already present and verified.")
        return
    rev = manifest["backbone_revision"]
    repo = manifest["backbone_repo"]
    url = f"https://huggingface.co/{repo}/resolve/{rev}/model.safetensors"
    temporary = None
    try:
        with (
            urllib.request.urlopen(url, timeout=120) as source,
            tempfile.NamedTemporaryFile(dir=model_dir, prefix="backbone-", suffix=".partial", delete=False) as target,
        ):
            temporary = Path(target.name)
            digest, size = hashlib.sha256(), 0
            while chunk := source.read(1024 * 1024):
                size += len(chunk)
                if size > 1500 * 1024 * 1024:
                    raise ValueError("Backbone artifact exceeds expected size bound")
                digest.update(chunk)
                target.write(chunk)
            target.flush()
            os.fsync(target.fileno())
        if digest.hexdigest() != expected_sha:
            raise ValueError("Backbone artifact hash differs from pinned manifest")
        os.replace(temporary, destination)
        print("DINOv3-L backbone.safetensors downloaded and SHA-256 verified.")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, default=DEFAULT_CHECKPOINT)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    model_dir = Settings().data_dir / "models" / "dinov3l-lora"
    model_dir.mkdir(parents=True, exist_ok=True)
    ensure_adapter(args.checkpoint, model_dir, manifest["source_checkpoint_sha256"], manifest["weights_sha256"])
    ensure_backbone(model_dir, manifest)


if __name__ == "__main__":
    main()
