"""Offline qualification against pinned, locally reviewed official source.

No fixture is labeled camera-authentic or synthetic. This measures implementation parity only.
The upstream constructor's redundant pretrained base download is suppressed; every tensor is
then replaced by the official task checkpoint with strict=True in BOTH implementations.
"""

import ast
import hashlib
import json
import platform
import time
from pathlib import Path
from types import SimpleNamespace

import timm
import torch
import torchvision
from huggingface_hub import PyTorchModelHubMixin
from PIL import Image
from safetensors.torch import load_file
from torchvision import transforms
from torchvision.transforms import functional

from services.api.app.config import Settings
from services.worker.inference.cf224 import CF224, MANIFEST_PATH, preprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ml" / "upstream"


def selected_nodes(file, names, namespace):
    tree = ast.parse((SOURCE / file).read_text(encoding="utf-8"))
    nodes = [
        node for node in tree.body if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names
    ]
    if len(nodes) != len(names):
        raise ValueError("Pinned upstream definitions missing")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE / file), "exec"), namespace)  # noqa: S102


def main():
    manifest = json.loads(MANIFEST_PATH.read_text())
    for file, expected in manifest["upstream_files"].items():
        assert hashlib.sha256((SOURCE / file).read_bytes()).hexdigest() == expected
    assert (
        hashlib.sha256((ROOT / manifest["adapter_path"]).read_bytes()).hexdigest()
        == manifest["adapter_sha256"]
    )
    settings = Settings()
    model_dir = settings.data_dir / "models" / "commfor-224"
    weights = model_dir / "model.safetensors"
    start = time.perf_counter()
    adapter = CF224(weights)
    load_seconds = time.perf_counter() - start

    def no_base_download(*args, **kwargs):
        kwargs["pretrained"] = False
        return timm.create_model(*args, **kwargs)

    namespace = {
        "torch": torch,
        "nn": torch.nn,
        "timm": SimpleNamespace(create_model=no_base_download),
        "PyTorchModelHubMixin": PyTorchModelHubMixin,
        "Tensor": torch.Tensor,
        "F": functional,
    }
    selected_nodes("models.py", {"ViTClassifier"}, namespace)
    reference = namespace["ViTClassifier"](input_size=224, device="cpu")
    reference.load_state_dict(load_file(str(weights)), strict=True)
    reference.eval()
    selected_nodes("custom_transforms.py", {"ToTensor_range"}, namespace)
    namespace.update(
        {"transforms": transforms, "ctrans": SimpleNamespace(ToTensor_range=namespace["ToTensor_range"])}
    )
    selected_nodes("dataloader.py", {"determine_resize_crop_sizes", "get_transform"}, namespace)
    native_transform = namespace["get_transform"](SimpleNamespace(input_size=224), mode="test")

    fixtures = model_dir / "parity-fixtures"
    fixtures.mkdir(exist_ok=True)
    rows = []
    for index, (width, height) in enumerate([(320, 256), (256, 384), (401, 273)]):
        # Deterministic textured raster exercises resize/crop, channel order and JPEG decoding.
        pixels = bytes((x * 17 + x // 11 + index * 29) % 256 for x in range(width * height * 3))
        image = Image.frombytes("RGB", (width, height), pixels)
        exif = Image.Exif()
        exif[274] = 6 if index == 1 else 1
        path = fixtures / f"qa-{index}.jpg"
        image.save(path, quality=91, exif=exif)
        with Image.open(path) as decoded:
            rgb = decoded.convert("RGB")
            native_tensor = native_transform(rgb)
            ours = preprocess(rgb)
        tensor_error = float((native_tensor - ours).abs().max())
        with torch.inference_mode():
            native_logit = float(reference(native_tensor.unsqueeze(0)).item())
        result = adapter.predict(path)
        error = abs(native_logit - result.raw_logit)
        assert tensor_error == 0.0, tensor_error
        assert error <= 1e-5, error
        rows.append(
            {
                "fixture_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "fixture": path.name,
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
    (model_dir / "qualification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    (ROOT / "docs/implementation_reports/cf224-parity.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
