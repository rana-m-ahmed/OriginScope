"""Start the three loopback-only services; Ctrl+C terminates the exact child processes."""

import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def python_in(environment):
    return ROOT / environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def main():
    api_python = python_in(".venv")
    node = shutil.which("node")
    if not api_python.exists() or not node or not (ROOT / "apps/web/.next/BUILD_ID").exists():
        raise SystemExit("Install dependencies and build apps/web first. See README.md.")
    env = os.environ.copy()
    env["ORIGINSCOPE_DATA"] = str(ROOT / ".data")
    model_receipt = ROOT / ".data/models/commfor-224/qualification.json"
    dinov3_receipt = ROOT / ".data/models/dinov3l-lora/qualification.json"
    worker_python = api_python
    if (model_receipt.exists() or dinov3_receipt.exists()) and python_in(".venv-ml").exists():
        if model_receipt.exists():
            env["ORIGINSCOPE_ENABLE_CF224"] = "1"
        if dinov3_receipt.exists():
            env["ORIGINSCOPE_ENABLE_DINOV3"] = "1"
        worker_python = python_in(".venv-ml")
    logs = ROOT / ".data/logs"
    logs.mkdir(parents=True, exist_ok=True)
    commands = [
        (
            "api",
            [
                str(api_python),
                "-m",
                "uvicorn",
                "services.api.app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8000",
                "--no-access-log",
            ],
            ROOT,
        ),
        ("worker", [str(worker_python), "-m", "services.worker"], ROOT),
        (
            "web",
            [node, "node_modules/next/dist/bin/next", "start", "--hostname", "127.0.0.1", "--port", "3000"],
            ROOT / "apps/web",
        ),
    ]
    children, handles = [], []
    try:
        for name, command, cwd in commands:
            handle = (logs / f"{name}.log").open("ab")
            handles.append(handle)
            children.append(
                subprocess.Popen(
                    command,
                    cwd=cwd,
                    env=env,
                    stdout=handle,
                    stderr=handle,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
            )
        print("OriginScope: http://127.0.0.1:3000 | API docs: http://127.0.0.1:8000/docs", flush=True)
        print("Press Ctrl+C to stop. Local logs: .data/logs", flush=True)
        while all(child.poll() is None for child in children):
            time.sleep(1)
        raise SystemExit("A service stopped. See .data/logs for details.")
    except KeyboardInterrupt:
        pass
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
        for handle in handles:
            handle.close()


if __name__ == "__main__":
    main()
