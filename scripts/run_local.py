"""Start the three loopback-only services; Ctrl+C terminates the exact child processes."""

import os
import shutil
import socket
import subprocess
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def python_in(environment):
    return ROOT / environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def build_web():
    web = ROOT / "apps/web"
    if not (web / "node_modules/next/dist/bin/next").exists():
        raise SystemExit("Web dependencies are missing. From the repository root run: npm.cmd --prefix apps/web ci")
    if os.name == "nt":
        command = ["cmd", "/c", "npm.cmd", "run", "build"]
    else:
        npm = shutil.which("npm")
        if not npm:
            raise SystemExit("npm is required to build the web application.")
        command = [npm, "run", "build"]
    print("Building the web application...", flush=True)
    subprocess.run(command, cwd=web, check=True)


def check_ports():
    for port in (3000, 8000):
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError as error:
                raise SystemExit(
                    f"Port {port} is already in use. Stop the existing service before starting OriginScope."
                ) from error


def wait_for_ready(children, timeout=90):
    deadline = time.monotonic() + timeout
    checks = (
        ("web", "http://127.0.0.1:3000/"),
        ("API and worker", "http://127.0.0.1:8000/health/ready"),
    )
    pending = dict(checks)
    while pending and time.monotonic() < deadline:
        for name, child in zip(("api", "worker", "web"), children):
            if child.poll() is not None:
                raise SystemExit(f"The {name} service exited with code {child.returncode}. Check .data/logs/{name}.log.")
        for name, url in tuple(pending.items()):
            try:
                with urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        del pending[name]
            except (OSError, URLError):
                pass
        if pending:
            time.sleep(1)
    if pending:
        raise SystemExit(f"Startup timed out waiting for {', '.join(pending)}. Check .data/logs.")


def main():
    api_python = python_in(".venv")
    node = shutil.which("node")
    if not api_python.exists() or not node:
        raise SystemExit("Python environment or Node.js is missing. See the one-time setup in README.md.")
    check_ports()
    build_web()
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
        wait_for_ready(children)
        print("OriginScope is ready: http://127.0.0.1:3000 | API docs: http://127.0.0.1:8000/docs", flush=True)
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
