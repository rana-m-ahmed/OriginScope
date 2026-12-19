"""Run the API and the durable worker together in a private Docker Space."""

import os
import signal
import subprocess
import sys
import time

from services.api.app.config import Settings


def main():
    settings = Settings()
    if not settings.secure_session or not settings.gateway_secret:
        raise SystemExit("Configure the exact HTTPS frontend origin and gateway secret.")
    if not os.environ.get("ORIGINSCOPE_DATA"):
        raise SystemExit("Configure an explicit data directory.")
    root = settings.data_dir
    disposable = os.getenv("ORIGINSCOPE_DISPOSABLE_FIXTURES") == "1"
    if not disposable and (not root.is_dir() or not root.is_mount()):
        raise SystemExit("A verified mounted POSIX volume is required for durable deployment.")
    if disposable:
        print("Disposable private QA mode. Data can be lost on restart. Use only fixtures.", flush=True)
    commands = [
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app", "--host", "0.0.0.0",
         "--port", "7860", "--workers", "1", "--no-access-log"],
        [sys.executable, "-m", "services.worker"],
    ]
    children = []
    stopping = False

    def stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        for command in commands:
            children.append(subprocess.Popen(command))
        while not stopping and all(child.poll() is None for child in children):
            time.sleep(0.5)
        if not stopping:
            raise SystemExit("API or worker stopped.")
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=15)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == "__main__":
    main()
