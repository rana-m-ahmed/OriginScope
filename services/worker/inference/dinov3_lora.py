"""Audited inference adapter for the team-trained DINOv3-L LoRA detector (aigi-ingest dinov3l-lora).

Reconstructs the exact NB-8/NB-9 model architecture (frozen timm vit_large_patch16_dinov3.lvd1689m
backbone + rank-16 attention LoRA + multi-layer TokenAttentionHead) and NB-9 native-resolution
5-crop evaluation protocol (EXIF orientation applied, 8-aligned 256 px crops, reflect-padded when
smaller than 256 px, no resize, mean crop logit).

Runtime uses safetensors only (backbone.safetensors + adapter.safetensors) with zero network access.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import math
import time
import warnings
from pathlib import Path

from .base import ModelInfo, ModelResult

ROOT = Path(__file__).resolve().parents[3]
MANIFEST_PATH = ROOT / "ml" / "dinov3l-manifest.json"


def manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def tta_boxes(height: int, width: int, size: int = 256, k: int = 5, align: int = 8) -> list[tuple[int, int]]:
    """Up to k distinct 8-aligned crop origins (y, x); center first, then four quadrant centers."""

    def aligned(value: int, hi: int) -> int:
        return int(min(max(0, (value // align) * align), max(0, (hi // align) * align)))

    candidates = [
        (height // 2, width // 2),
        (height // 4, width // 4),
        (height // 4, 3 * width // 4),
        (3 * height // 4, width // 4),
        (3 * height // 4, 3 * width // 4),
    ]
    boxes: list[tuple[int, int]] = []
    for cy, cx in candidates:
        origin = (aligned(cy - size // 2, height - size), aligned(cx - size // 2, width - size))
        if origin not in boxes:
            boxes.append(origin)
        if len(boxes) >= k:
            break
    return boxes


def _to_rgb_array(image):
    import numpy as np

    mode = image.mode
    if mode in ("I;16", "I;16B", "I;16L", "I;16N", "I"):
        arr = np.asarray(image).astype(np.float64)
        arr = np.clip(np.round(arr / 257.0) if arr.max() > 255 else arr, 0, 255).astype(np.uint8)
        return np.ascontiguousarray(np.repeat(arr[..., None], 3, axis=2))
    if mode == "F":
        raise ValueError("MODEL_INPUT_INVALID")
    if mode == "P":
        image = image.convert("RGBA") if "transparency" in image.info else image.convert("RGB")
    elif mode in ("LA", "PA", "La", "RGBa"):
        image = image.convert("RGBA")
    elif mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")
    arr = np.asarray(image)
    if arr.ndim == 3 and arr.shape[2] == 4:
        arr = arr[..., :3]
    return np.ascontiguousarray(arr, dtype=np.uint8)


def _exif_grid_offset(orient: int | None, w: int, h: int, m: int = 16) -> tuple[int, int]:
    mapping = {
        2: ("w", None),
        3: ("w", "h"),
        4: (None, "h"),
        5: (None, None),
        6: ("h", None),
        7: ("h", "w"),
        8: (None, "w"),
    }
    ax_x, ax_y = mapping.get(int(orient) if orient else 1, (None, None))
    dims = {"w": w, "h": h, None: 0}
    return dims[ax_x] % m, dims[ax_y] % m


def decode_rgb_oriented(path: Path):
    """Decode still image to HxWx3 uint8 RGB with EXIF orientation applied (matching NB-9)."""
    from PIL import Image, ImageOps

    previous_max = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = 30_000_000
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as image:
                fmt = (image.format or "").upper()
                if getattr(image, "n_frames", 1) > 1 and fmt != "MPO":
                    raise ValueError("MODEL_INPUT_ANIMATED")
                image.load()
                orient = None
                try:
                    orient = image.getexif().get(0x0112)
                except Exception:  # noqa: BLE001
                    orient = None
                src_w, src_h = image.size
                exif_rot = orient not in (None, 1)
                if exif_rot:
                    image = ImageOps.exif_transpose(image)
                arr = _to_rgb_array(image)
                if exif_rot and fmt in ("JPEG", "MPO"):
                    ox, oy = _exif_grid_offset(orient, src_w, src_h, 16)
                    if ox or oy:
                        import numpy as np

                        arr = np.ascontiguousarray(arr[oy:, ox:])
                return arr
    finally:
        Image.MAX_IMAGE_PIXELS = previous_max


def crops_of(arr, size: int = 256, k: int = 5):
    import numpy as np

    height, width = arr.shape[:2]
    if height < size or width < size:
        arr = np.pad(arr, ((0, max(0, size - height)), (0, max(0, size - width)), (0, 0)), mode="reflect")
        height, width = arr.shape[:2]
    return np.stack([arr[y : y + size, x : x + size] for y, x in tta_boxes(height, width, size, k)])


def preprocess_native_crops(path: Path, size: int = 256, k: int = 5):
    import numpy as np
    import torch

    arr = decode_rgb_oriented(path)
    crops = crops_of(arr, size=size, k=k)
    return torch.from_numpy(np.ascontiguousarray(crops)).permute(0, 3, 1, 2).contiguous()


def _build_architecture(model_cfg: dict, backbone_state: dict):
    import timm
    import torch
    import torch.nn.functional as F
    from torch import nn

    class LoRALinear(nn.Module):
        def __init__(self, base: nn.Linear, r: int, alpha: float, dropout: float = 0.0) -> None:
            super().__init__()
            self.base = base
            for param in self.base.parameters():
                param.requires_grad_(False)
            self.r, self.scale = r, alpha / r
            self.A = nn.Parameter(torch.empty(r, base.in_features))
            self.B = nn.Parameter(torch.zeros(base.out_features, r))
            nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
            self.drop = nn.Dropout(dropout) if dropout > 0 else nn.Identity()

        @property
        def weight(self):
            return self.base.weight

        @property
        def bias(self):
            return self.base.bias

        @property
        def in_features(self):
            return self.base.in_features

        @property
        def out_features(self):
            return self.base.out_features

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            y = self.base(x)
            delta = F.linear(F.linear(self.drop(x), self.A.to(x.dtype)), self.B.to(x.dtype))
            return y + delta * self.scale

    class TokenAttentionHead(nn.Module):
        def __init__(self, dim: int, n_layers: int, hid: int, heads: int, dropout: float) -> None:
            super().__init__()
            self.norms = nn.ModuleList(nn.LayerNorm(dim) for _ in range(n_layers))
            self.proj = nn.ModuleList(nn.Linear(dim, hid) for _ in range(n_layers))
            self.q = nn.Parameter(torch.randn(n_layers, 1, hid) * 0.02)
            self.attn = nn.ModuleList(nn.MultiheadAttention(hid, heads, batch_first=True) for _ in range(n_layers))
            self.mlp = nn.Sequential(
                nn.LayerNorm(hid * n_layers),
                nn.Dropout(dropout),
                nn.Linear(hid * n_layers, hid),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(hid, 1),
            )

        def forward(self, tokens: list[torch.Tensor]) -> torch.Tensor:
            outs = []
            for idx, tok in enumerate(tokens):
                z = self.proj[idx](self.norms[idx](tok.float()))
                q = self.q[idx].expand(z.shape[0], -1, -1)
                out, _ = self.attn[idx](q, z, z, need_weights=False)
                outs.append(out[:, 0])
            return self.mlp(torch.cat(outs, -1)).squeeze(-1)

    class Detector(nn.Module):
        def __init__(self, cfg: dict, base_state: dict) -> None:
            super().__init__()
            self.cfg = cfg
            self.backbone = timm.create_model(
                cfg["backbone"], pretrained=False, num_classes=0, img_size=cfg["img_size"]
            )
            self.backbone.load_state_dict(base_state, strict=True)
            for param in self.backbone.parameters():
                param.requires_grad_(False)
            n_blocks = len(self.backbone.blocks)
            self.layers = sorted({(i if i >= 0 else n_blocks + i) for i in cfg["head_layers"]})
            if not self.layers or self.layers[0] < 0 or self.layers[-1] >= n_blocks:
                raise ValueError("MODEL_CONFIGURATION_INVALID")
            if cfg["lora_rank"] > 0:
                targets = set(cfg["lora_targets"]) | ({"fc1", "fc2"} if cfg.get("lora_mlp") else set())
                blocks = list(self.backbone.blocks)[: self.layers[-1] + 1]
                if cfg.get("lora_last_n", 0) > 0:
                    blocks = blocks[-cfg["lora_last_n"] :]
                injected = 0
                for blk in blocks:
                    for parent in (getattr(blk, "attn", None), getattr(blk, "mlp", None)):
                        if parent is None:
                            continue
                        if getattr(parent, "q_bias", None) is not None and hasattr(parent, "qkv_bias_separate"):
                            parent.qkv_bias_separate = True
                        for name, mod in list(parent.named_children()):
                            if name in targets and isinstance(mod, nn.Linear):
                                setattr(
                                    parent,
                                    name,
                                    LoRALinear(
                                        mod, cfg["lora_rank"], cfg["lora_alpha"], cfg.get("lora_dropout", 0.0)
                                    ),
                                )
                                injected += 1
                if not injected:
                    raise RuntimeError("NO_LORA_TARGETS_FOUND")
            self.head = TokenAttentionHead(
                self.backbone.embed_dim,
                len(self.layers),
                cfg["head_dim"],
                cfg["head_heads"],
                cfg["head_dropout"],
            )
            pc = self.backbone.pretrained_cfg
            self.register_buffer("mean", torch.tensor(pc.get("mean", (0.5,) * 3)).view(1, 3, 1, 1) * 255, False)
            self.register_buffer("std", torch.tensor(pc.get("std", (0.5,) * 3)).view(1, 3, 1, 1) * 255, False)

        def forward(self, x_uint8: torch.Tensor) -> torch.Tensor:
            x = (x_uint8.float() - self.mean) / self.std
            inter = self.backbone.forward_intermediates(
                x,
                indices=self.layers,
                return_prefix_tokens=True,
                norm=True,
                output_fmt="NLC",
                intermediates_only=True,
            )
            return self.head([torch.cat([pre, pat], 1) for pat, pre in inter])

    return Detector(model_cfg, backbone_state)


class DINOv3LoRA:
    def __init__(self, model_dir: Path, *, verify_runtime: bool = True):
        import torch
        from safetensors.torch import load_file

        self.info = manifest()
        if verify_runtime:
            for package, expected in self.info["runtime"].items():
                actual = importlib.metadata.version(package)
                if actual != expected and not (package == "torchvision" and actual == f"{expected}+cpu"):
                    raise ValueError("MODEL_RUNTIME_NOT_QUALIFIED")
        backbone_path = model_dir / "backbone.safetensors"
        adapter_path = model_dir / "adapter.safetensors"
        for file_path, expected_key in (
            (backbone_path, "backbone_sha256"),
            (adapter_path, "weights_sha256"),
        ):
            if not file_path.is_file():
                raise ValueError("MODEL_ASSET_MISSING")
            with file_path.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != self.info[expected_key]:
                    raise ValueError("MODEL_CHECKSUM_MISMATCH")

        torch.set_num_threads(2)
        backbone_state = load_file(str(backbone_path), device="cpu")
        self.model = _build_architecture(self.info["architecture"], backbone_state)
        adapter_state = load_file(str(adapter_path), device="cpu")
        trainable = {name for name, param in self.model.named_parameters() if param.requires_grad}
        if set(adapter_state) != trainable:
            raise ValueError("MODEL_STATE_KEYS_MISMATCH")
        self.model.load_state_dict(adapter_state, strict=False)
        self.model.eval()
        self.img_size = int(self.info["architecture"]["img_size"])
        self.crops = int(self.info["processor"]["crops"])

    def describe(self) -> ModelInfo:
        return ModelInfo(**{key: self.info[key] for key in ModelInfo.__dataclass_fields__})

    def predict(self, path: Path) -> ModelResult:
        import torch

        start = time.perf_counter()
        tensor = preprocess_native_crops(path, size=self.img_size, k=self.crops)
        with torch.inference_mode():
            logits = self.model(tensor).float()
            raw = float(logits.mean().item())
            score = float(torch.sigmoid(torch.tensor(raw, dtype=torch.float64)).item())
        if not math.isfinite(raw) or not math.isfinite(score):
            raise ValueError("MODEL_NONFINITE_OUTPUT")
        return ModelResult(
            raw_logit=raw,
            sigmoid_score=score,
            latency_seconds=time.perf_counter() - start,
            device="cpu",
            precision="float32",
        )
