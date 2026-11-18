"""Frozen-plan development stress test of the actual qualified checkpoint.

Requires retained, rights-documented 2026-11-16 parent sources and .venv-ml.
Use --prepare before --run. Raw images/capabilities remain under ignored .data.
No training, threshold selection, model replacement or independent accuracy claim.
"""

import argparse
import hashlib
import io
import json
import os
import random
import secrets
import time
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageFilter, ImageOps
from pypdf import PdfReader

from scripts.verify_report_bundle import verify
from services.api.app.config import Settings
from services.api.app.main import create_app
from services.worker.benchmarks.metrics import calculate
from services.worker.forensics.technical import inspect_technical
from services.worker.inference.isolated import IsolatedCF224
from services.worker.pipeline import Worker

ROOT = Path(".data/detection-robustness-20261118")
PARENTS = Path(".data/rigorous-campaign-20261116/prepared.json")
CONDITIONS = (
    "rgb_png",
    "jpeg95_444",
    "jpeg40_420",
    "double_jpeg75_40",
    "webp60",
    "thumbnail64",
    "blur12",
    "unsharp",
    "noise2",
    "gamma12",
    "grayscale",
    "crop75",
    "border64",
)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    sources = json.loads(PARENTS.read_bytes())["sources"]
    assert len(sources) == 16
    parents = []
    for row in sources:
        raw = Path(row["path"]).read_bytes()
        parents.append({"id": row["id"], "label": row["label"], "sha256": digest(raw)})
    plan = {
        "schema": "detection-stress-v1",
        "frozen_at": datetime.now(UTC).isoformat(),
        "conditions": CONDITIONS,
        "parents": parents,
        "parent_count": 16,
        "prepared_sources_sha256": digest(PARENTS.read_bytes()),
        "manifest_sha256": digest(Path("ml/cf224-manifest.json").read_bytes()),
        "script_sha256": digest(Path(__file__).read_bytes().replace(b"\r\n", b"\n")),
        "diagnostic_threshold": 0.5,
        "scope": "Reused development parents: eight camera photos, eight tool-generated images, 208 dependent variants. Test-only threshold 0.5 is frozen, uncalibrated and never installed in production. No training or threshold fitting.",
        "normalization": "Encoded RGB center fit to 512x512 with Lanczos, then named transform. Metadata stripped. JPEG optimize/progressive False. Noise uses per-parent SHA256 seed. No EXIF transpose.",
        "api_checks": "All sixteen original parents through Deep analysis; two PDF/JSON/ZIP exports; extreme-aspect input rejection; original immutability; cleanup.",
        "limits": [
            "Previously inspected convenience samples",
            "One AI tool family, version undisclosed",
            "Camera training ancestry unverified",
            "No independent generalization or calibration evidence",
            "Haar measurements and crop coverage are context, never origin scores",
        ],
    }
    raw = json.dumps(plan, sort_keys=True, indent=2).encode()
    with (ROOT / "plan.json").open("xb") as stream:
        stream.write(raw)
    (ROOT / "plan.sha256").write_text(digest(raw) + "\n")
    print(json.dumps({"prepared": True, "plan_sha256": digest(raw)}), flush=True)


def transform(image, condition, seed):
    view = ImageOps.fit(image.convert("RGB"), (512, 512), method=Image.Resampling.LANCZOS)
    options, format = {}, "PNG"
    if condition == "double_jpeg75_40":
        first = io.BytesIO()
        view.save(first, format="JPEG", quality=75, subsampling=2)
        with Image.open(io.BytesIO(first.getvalue())) as encoded:
            view = encoded.convert("RGB")
    if condition.startswith("jpeg") or condition == "double_jpeg75_40":
        format = "JPEG"
        options = {
            "quality": 95 if condition == "jpeg95_444" else 40,
            "subsampling": 0 if condition == "jpeg95_444" else 2,
            "optimize": False,
            "progressive": False,
        }
    elif condition == "webp60":
        format, options = "WEBP", {"quality": 60, "method": 4}
    elif condition == "thumbnail64":
        view = view.resize((64, 64), Image.Resampling.LANCZOS)
    elif condition == "blur12":
        view = view.filter(ImageFilter.GaussianBlur(1.2))
    elif condition == "unsharp":
        view = view.filter(ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3))
    elif condition == "noise2":
        rng = random.Random(seed)
        view = Image.frombytes(
            "RGB", view.size, bytes(min(255, max(0, v + rng.randint(-2, 2))) for v in view.tobytes())
        )
    elif condition == "gamma12":
        view = view.point([round(255 * (v / 255) ** 1.2) for v in range(256)] * 3)
    elif condition == "grayscale":
        view = ImageOps.grayscale(view).convert("RGB")
    elif condition == "crop75":
        view = view.crop((64, 64, 448, 448))
    elif condition == "border64":
        view = ImageOps.expand(view, border=64, fill=(245, 245, 245))
    elif condition != "rgb_png":
        raise ValueError("Unknown condition")
    output = io.BytesIO()
    view.save(output, format=format, **options)
    return output.getvalue(), format


def run():
    plan_raw = (ROOT / "plan.json").read_bytes()
    assert digest(plan_raw) == (ROOT / "plan.sha256").read_text().strip()
    plan = json.loads(plan_raw)
    assert list(CONDITIONS) == plan["conditions"]
    assert digest(PARENTS.read_bytes()) == plan["prepared_sources_sha256"]
    assert digest(Path(__file__).read_bytes().replace(b"\r\n", b"\n")) == plan["script_sha256"]
    assert digest(Path("ml/cf224-manifest.json").read_bytes()) == plan["manifest_sha256"]
    if (ROOT / "results.json").exists():
        raise SystemExit("Existing completed evaluation is immutable; choose a new ROOT for a new plan.")
    os.environ["ORIGINSCOPE_ENABLE_CF224"] = "1"
    models = ROOT / "models/commfor-224"
    models.mkdir(parents=True, exist_ok=True)
    source_models = Path(".data/models/commfor-224")
    if not (models / "model.safetensors").exists():
        os.link((source_models / "model.safetensors").resolve(), models / "model.safetensors")
    (models / "qualification.json").write_bytes((source_models / "qualification.json").read_bytes())
    app = create_app(Settings(data_dir=ROOT.resolve()))
    adapter = IsolatedCF224(models / "model.safetensors")
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    worker.cf224 = adapter
    sources = json.loads(PARENTS.read_bytes())["sources"]
    rows, checks, analyses = [], [], []
    try:
        for parent in plan["parents"]:
            source = next(s for s in sources if s["id"] == parent["id"])
            raw = Path(source["path"]).read_bytes()
            assert digest(raw) == parent["sha256"]
            with Image.open(io.BytesIO(raw)) as original:
                rgb = original.convert("RGB")
            for condition in CONDITIONS:
                encoded, format = transform(rgb, condition, parent["sha256"])
                path = ROOT / "quarantine" / (parent["id"] + "__" + condition)
                path.write_bytes(encoded)
                started = time.perf_counter()
                result = adapter.predict(path)
                measured = inspect_technical(path)
                rows.append(
                    {
                        "image_id": path.name,
                        "parent_id": parent["id"],
                        "source": "retained-camera" if parent["label"] == 0 else "retained-generated",
                        "label": parent["label"],
                        "condition": condition,
                        "sha256": digest(encoded),
                        "status": "COMPLETED",
                        "raw_logit": result.raw_logit,
                        "sigmoid_score": result.sigmoid_score,
                        "latency_seconds": result.latency_seconds,
                        "total_seconds": time.perf_counter() - started,
                        "format": format,
                        "context": measured["multiscale_diagnostics"],
                        "coverage": measured["model_input_geometry"],
                    }
                )
                assert digest(path.read_bytes()) == digest(encoded)
                path.unlink()
            print(json.dumps({"parent": parent["id"], "completed_predictions": len(rows)}), flush=True)
        with TestClient(app) as client:
            for index, parent in enumerate(plan["parents"]):
                source = next(s for s in sources if s["id"] == parent["id"])
                raw = Path(source["path"]).read_bytes()
                with Image.open(io.BytesIO(raw)) as image:
                    media = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}[image.format]
                headers = {"Authorization": "Bearer " + secrets.token_urlsafe(32)}
                upload = client.post("/v1/evidence", content=raw, headers={**headers, "Content-Type": media})
                upload.raise_for_status()
                eid = upload.json()["evidence_id"]
                try:
                    response = client.post(
                        "/v1/analyses", json={"evidence_id": eid, "mode": "deep"}, headers=headers
                    )
                    response.raise_for_status()
                    aid = response.json()["analysis_id"]
                    assert worker.process_one()
                    analysis = client.get("/v1/analyses/" + aid, headers=headers).json()
                    assert analysis["status"] == "COMPLETED", analysis["stages"]
                    structural = next(
                        f for f in analysis["findings"] if f["method_id"] == "bounded-raster-diagnostics"
                    )
                    assert structural["method_version"] == "v3"
                    assert structural["value"]["multiscale_diagnostics"]["origin_threshold"] is None
                    assert digest(app.state.store.original(parent["sha256"]).read_bytes()) == parent["sha256"]
                    analyses.append(
                        {
                            "parent": parent["id"],
                            "status": analysis["status"],
                            "verdict": analysis["assessment"]["verdict"]["code"],
                            "stages": len(analysis["stages"]),
                        }
                    )
                    if index in (0, 8):
                        response = client.post("/v1/reports", json={"analysis_id": aid}, headers=headers)
                        response.raise_for_status()
                        rid = response.json()["report_id"]
                        assert worker.process_one()
                        base = "/v1/reports/" + rid
                        pdf = client.get(base + "/pdf", headers=headers)
                        pdf.raise_for_status()
                        assert len(PdfReader(io.BytesIO(pdf.content)).pages) == 2
                        bundle = client.get(base + "/bundle", headers=headers)
                        bundle.raise_for_status()
                        archive = ROOT / (parent["id"] + "-bundle.zip")
                        archive.write_bytes(bundle.content)
                        assert verify(archive)["status"] == "BYTE_AND_REFERENCE_CHECKS_PASSED"
                        checks.append({"check": "report-export:" + parent["id"], "passed": True})
                finally:
                    response = client.delete("/v1/evidence/" + eid, headers=headers)
                    response.raise_for_status()
                print(json.dumps({"api_parent": parent["id"], "status": analysis["status"]}), flush=True)
        metrics = {
            condition: calculate(
                [r for r in rows if r["condition"] == condition],
                "FULL_SYNTHETIC_ORIGIN_BINARY",
                threshold=plan["diagnostic_threshold"],
            )
            for condition in CONDITIONS
        }
        output = {
            "plan_sha256": digest(plan_raw),
            "scope": plan["scope"],
            "rows": rows,
            "per_condition": metrics,
            "api_analyses": analyses,
            "checks": checks,
            "unique_parents": 16,
            "variant_count": len(rows),
            "model": adapter.describe().__dict__,
            "limits": plan["limits"],
        }
        with (ROOT / "results.json").open("x", encoding="utf-8") as stream:
            json.dump(output, stream, indent=2, allow_nan=False)
        print(
            json.dumps({"variants": len(rows), "api_analyses": len(analyses), "checks": checks}), flush=True
        )
    finally:
        adapter.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare", action="store_true")
    group.add_argument("--run", action="store_true")
    args = parser.parse_args()
    prepare() if args.prepare else run()
