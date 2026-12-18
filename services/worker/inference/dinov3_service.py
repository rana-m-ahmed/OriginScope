"""Resident DINOv3-L LoRA child. Parent-pipe EOF exits even while a native inference is active."""

import json
import os
import queue
import sys
import threading
from dataclasses import asdict
from pathlib import Path

from services.worker.processes import ProcessFailure

from .dinov3_lora import DINOv3LoRA
from .input_policy import validate_native_crop_input


def main():
    requests = queue.Queue(maxsize=2)

    def reader():
        while line := sys.stdin.buffer.readline(4097):
            if len(line) > 4096:
                os._exit(2)
            try:
                requests.put_nowait(json.loads(line))
            except (ValueError, queue.Full):
                os._exit(2)
        os._exit(0)

    model_dir = Path(sys.argv[1]).resolve()
    root = model_dir.parents[1]
    adapter = DINOv3LoRA(model_dir)
    # Import native numerical libraries before a Windows stdin-reader thread blocks in CRT I/O.
    threading.Thread(target=reader, daemon=True).start()
    print(json.dumps({"ready": True, "model": asdict(adapter.describe())}), flush=True)
    while True:
        body = requests.get()
        try:
            path = Path(body["path"]).resolve(strict=True)
            if (
                body.get("operation") != "predict"
                or not any(path.is_relative_to(root / folder) for folder in ("originals", "quarantine"))
                or path.stat().st_size > 20 * 1024 * 1024
            ):
                raise ValueError("MODEL_INPUT_INVALID")
            validate_native_crop_input(path)
            result = {"request_id": body["request_id"], "ok": True, "result": asdict(adapter.predict(path))}
        except (ValueError, OSError, KeyError, TypeError, ProcessFailure):
            result = {"request_id": body.get("request_id"), "ok": False}
        print(json.dumps(result, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
