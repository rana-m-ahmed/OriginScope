"""Modal deployment wrapper for OriginScope (API + worker + ExifTool + C2PA + CF-224 + FVT-639).

One-time setup (run from the repository root after `pip install modal` and `modal setup`):
  1. Upload the verified local frozen model weights into the persistent Modal Volume:
       modal volume create originscope-data
       modal volume put originscope-data .data/models /models
  2. Create the required gateway secret (must match Vercel's ORIGINSCOPE_GATEWAY_SECRET):
       modal secret create originscope-secrets \
         ORIGINSCOPE_FRONTEND_ORIGIN=https://your-app.vercel.app \
         ORIGINSCOPE_GATEWAY_SECRET=<32-plus-random-characters>
  3. Deploy:
       modal deploy modal_app.py

Notes:
  - Runs as a single container (`max_containers=1`) so SQLite WAL has one writer while
    scaling down to $0 after 5 minutes of inactivity (`scaledown_window=300`).
  - Core API/forensics run in system Python; the worker runs in isolated `/opt/originscope/.venv-ml`
    so `numpy` pins for `requirements.forensics.txt` and `ml/requirements.lock` never collide.
"""

import os
import subprocess
import sys
from pathlib import Path

import modal

APP_ROOT = "/opt/originscope"
ML_PYTHON = f"{APP_ROOT}/.venv-ml/bin/python"
IGNORE_DIRS = ["**/__pycache__", "**/*.pyc", "**/tests", "**/.pytest_cache", "**/.ruff_cache"]

volume = modal.Volume.from_name("originscope-data", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libimage-exiftool-perl")
    .env(
        {
            "PYTHONUNBUFFERED": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PIP_NO_CACHE_DIR": "1",
            "PYTHONPATH": APP_ROOT,
            "ORIGINSCOPE_DATA": "/data",
            "ORIGINSCOPE_TOKEN_HOURS": "24",
            "ORIGINSCOPE_ENABLE_CF224": "1",
            "ORIGINSCOPE_ENABLE_DINOV3": "1",
            "ORIGINSCOPE_PREWARM_MODELS": "0",
        }
    )
    .add_local_file("requirements.lock", f"{APP_ROOT}/requirements.lock", copy=True)
    .add_local_file("requirements.forensics.txt", f"{APP_ROOT}/requirements.forensics.txt", copy=True)
    .add_local_file("ml/requirements.lock", f"{APP_ROOT}/ml/requirements.lock", copy=True)
    .run_commands(
        f"pip install -r {APP_ROOT}/requirements.lock -r {APP_ROOT}/requirements.forensics.txt",
        f"python -m venv {APP_ROOT}/.venv-ml",
        f"{ML_PYTHON} -m pip install --upgrade pip",
        # Install matching Linux CPU wheels for both torch and torchvision so C++ ops (torchvision::nms) match ABI.
        f"{ML_PYTHON} -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.0+cpu torchvision==0.29.0+cpu",
        f"{ML_PYTHON} -m pip install -r {APP_ROOT}/ml/requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu",
        f"{ML_PYTHON} -m pip install -r {APP_ROOT}/requirements.lock -r {APP_ROOT}/requirements.forensics.txt",
        f"{ML_PYTHON} -c \"import importlib.metadata as m, timm, torch, torchvision; "
        "expected={'torch':'2.14.0+cpu','torchvision':'0.29.0+cpu','timm':'1.0.31','pillow':'13.0.0','numpy':'2.5.5','safetensors':'0.8.0'}; "
        "got={k:m.version(k) for k in expected}; print('ML_RUNTIME:', got); assert got==expected, got\"",
    )
    .add_local_dir("services", f"{APP_ROOT}/services", ignore=IGNORE_DIRS)
    .add_local_dir("ml", f"{APP_ROOT}/ml", ignore=IGNORE_DIRS)
    .add_local_dir("policies", f"{APP_ROOT}/policies", ignore=IGNORE_DIRS)
    .add_local_dir("packages/report-theme", f"{APP_ROOT}/packages/report-theme", ignore=IGNORE_DIRS)
    .add_local_dir("apps/web/public/report-fonts", f"{APP_ROOT}/apps/web/public/report-fonts", ignore=IGNORE_DIRS)
)

app = modal.App("originscope-backend", image=image)


@app.cls(
    cpu=4.0,
    memory=8192,
    timeout=300,
    max_containers=1,
    scaledown_window=300,
    volumes={"/data": volume},
    secrets=[modal.Secret.from_name("originscope-secrets")],
)
class OriginScopeBackend:
    worker: subprocess.Popen | None = None

    @modal.enter()
    def start_worker(self) -> None:
        Path("/data").mkdir(parents=True, exist_ok=True)
        os.chdir(APP_ROOT)
        if APP_ROOT not in sys.path:
            sys.path.insert(0, APP_ROOT)
        worker_py = ML_PYTHON if Path(ML_PYTHON).is_file() else sys.executable
        self.worker = subprocess.Popen([worker_py, "-m", "services.worker"])

    @modal.exit()
    def stop_worker(self) -> None:
        if self.worker is not None and self.worker.poll() is None:
            self.worker.terminate()
            try:
                self.worker.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.worker.kill()
                self.worker.wait()
        try:
            volume.commit()
        except Exception as exc:  # noqa: BLE001 -- best-effort flush on container exit
            print(f"Warning: volume commit on exit failed ({type(exc).__name__})", flush=True)

    @modal.asgi_app()
    def api(self):
        from services.api.app.main import create_app

        return create_app()
