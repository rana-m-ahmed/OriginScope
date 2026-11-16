"""Acquire documented camera assets and build deterministic, parent-linked challenge conditions."""

import argparse
import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import httpx
from PIL import Image, ImageOps
from PIL import __version__ as pillow_version

ROOT = Path(".data/rigorous-campaign-20261116")
REGISTRY = "https://github.com/scikit-image/scikit-image/blob/v0.26.0/src/skimage/data/_registry.py"
DOCS = "https://scikit-image.org/docs/stable/api/skimage.data.html"
CAMERA = {
    "astronaut": (
        "astronaut.png",
        "88431cd9653ccd539741b555fb0a46b61558b301d4110412b5bc28b5e3ea6cb5",
        "NASA photograph, public domain",
    ),
    "camera": (
        "camera.png",
        "b0793d2adda0fa6ae899c03989482bff9a42d3d5690fc7e3648f2795d730c23a",
        "Lav Varshney, CC0",
    ),
    "chelsea": (
        "chelsea.png",
        "596aa1e7cb875eb79f437e310381d26b338a81c2da23439704a73c4651e8c4bb",
        "Stefan van der Walt, CC0",
    ),
    "clock": (
        "clock_motion.png",
        "f029226b28b642e80113d86622e9b215ee067a0966feaf5e60604a1e05733955",
        "Stefan van der Walt, public domain",
    ),
    "coffee": (
        "coffee.png",
        "cc02f8ca188b167c775a7101b5d767d1e71792cf762c33d6fa15a4599b5a8de7",
        "Rachel Michetti, CC0",
    ),
    "eagle": (
        "eagle.png",
        "928f1bbe7403b533265f56db3a6b07c835dfa8e2513f5c5075ca2f1960f6179e",
        "Dayane Machado, CC0",
    ),
    "grass": (
        "grass.png",
        "b6b6022426b38936c43a4ac09635cd78af074e90f42ffa8227ac8b7452d39f89",
        "CC0 photograph via scikit-image",
    ),
    "rocket": (
        "rocket.jpg",
        "c2dd0de7c538df8d111e479619b129464d0269d0ae5fd18ca91d33a7fdfea95c",
        "SpaceX photograph, public domain",
    ),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def download_one(item):
    name, (filename, expected, rights) = item
    target = ROOT / "sources" / ("camera-" + filename)
    candidates = [
        f"https://raw.githubusercontent.com/scikit-image/scikit-image/v0.26.0/src/skimage/data/{filename}",
        f"https://gitlab.com/scikit-image/data/-/raw/5c090b56df3988d988ff97928e2ef2d2cbe38e1b/{filename}",
    ]
    failures = []
    for url in candidates:
        try:
            with httpx.stream("GET", url, follow_redirects=True, timeout=45) as response:
                response.raise_for_status()
                data = bytearray()
                for chunk in response.iter_bytes():
                    data.extend(chunk)
                    if len(data) > 20 * 1024 * 1024:
                        raise ValueError("Source byte limit")
            if digest(data) != expected:
                raise ValueError("Pinned registry hash mismatch")
            target.write_bytes(data)
            return {
                "id": "camera-" + name,
                "scene": name,
                "label": 0,
                "path": str(target),
                "sha256": expected,
                "source": url,
                "registry": REGISTRY,
                "rights": rights,
                "rights_source": DOCS + "#skimage.data." + name,
                "label_basis": "Documented historical camera photograph; not independent sensor/ancestry certification",
                "acquired_at": datetime.now(UTC).isoformat(),
            }
        except (httpx.HTTPError, ValueError) as exc:
            failures.append(type(exc).__name__)
    raise RuntimeError(f"Could not obtain pinned camera asset {name}: {failures}")


def download():
    (ROOT / "sources").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(download_one, CAMERA.items()))
    (ROOT / "camera-sources.json").write_text(json.dumps(rows, indent=2) + "\n")
    print("Downloaded and registry-verified", len(rows), "camera photographs")


def prepare():
    plan_bytes = (ROOT / "plan.json").read_bytes()
    assert digest(plan_bytes) == (ROOT / "plan.sha256").read_text().strip()
    plan = json.loads(plan_bytes)
    sources = json.loads((ROOT / "camera-sources.json").read_bytes())
    generation = json.loads((ROOT / "generation-receipts.json").read_bytes())
    assert {row["scene"] for row in generation} == set(plan["camera_names"])
    sources += generation
    assert len(sources) == 16 and len({r["sha256"] for r in sources}) == 16
    variants = ROOT / "variants"
    variants.mkdir(exist_ok=True)
    rows = []
    for source in sources:
        path = Path(source["path"])
        assert digest(path.read_bytes()) == source["sha256"]
        with Image.open(path) as original:
            original.load()
            rgb = original.convert("RGB")
            rgb = Image.frombytes(
                "RGB", rgb.size, rgb.tobytes()
            )  # Drop all metadata without touching originals.
        matched = ImageOps.fit(rgb, (512, 512), method=Image.Resampling.LANCZOS)
        for condition in plan["conditions"]:
            view = rgb if condition == "native_rgb_png" else matched
            if condition == "matched256_jpeg70":
                view = matched.resize((256, 256), Image.Resampling.LANCZOS)
            encoding = "JPEG" if "jpeg" in condition else "WEBP" if "webp" in condition else "PNG"
            parameters = (
                {"subsampling": 2, "quality": 90 if condition.endswith("90") else 70, "optimize": False}
                if encoding == "JPEG"
                else {"quality": 80, "method": 4}
                if encoding == "WEBP"
                else {"compress_level": 6}
            )
            output = io.BytesIO()
            view.save(output, format=encoding, **parameters)
            content = output.getvalue()
            identifier = source["id"] + "__" + condition
            destination = variants / (identifier + {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}[encoding])
            destination.write_bytes(content)
            rows.append(
                {
                    "image_id": identifier,
                    "parent_id": source["id"],
                    "scene": source["scene"],
                    "label": source["label"],
                    "condition": condition,
                    "format": encoding,
                    "sha256": digest(content),
                    "width": view.width,
                    "height": view.height,
                    "path": str(destination),
                    "bytes": len(content),
                    "parameters": parameters,
                    "source": source["source"],
                    "rights": source["rights"],
                }
            )
    payload = {
        "schema": "prepared-image-challenge-v1",
        "plan_sha256": digest(plan_bytes),
        "pillow_version": pillow_version,
        "prepared_at": datetime.now(UTC).isoformat(),
        "sources": sources,
        "rows": rows,
    }
    encoded = json.dumps(payload, sort_keys=True, indent=2).encode()
    with (ROOT / "prepared.json").open("xb") as handle:
        handle.write(encoded)
    (ROOT / "prepared.sha256").write_text(digest(encoded) + "\n")
    print("Prepared", len(rows), "rows from", len(sources), "parents; frozen digest", digest(encoded))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("download", "prepare"))
    args = parser.parse_args()
    download() if args.action == "download" else prepare()
