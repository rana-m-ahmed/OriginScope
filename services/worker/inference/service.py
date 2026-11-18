"""Resident CF224 child. Parent-pipe EOF exits even while a native inference is active."""

import json
import os
import queue
import sys
import threading
from dataclasses import asdict
from pathlib import Path

from services.worker.processes import ProcessFailure

from .cf224 import CF224
from .input_policy import validate_input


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
        os._exit(0)  # Parent died/closed its pipe: terminate the native runtime, not just the input thread.

    weights = Path(sys.argv[1]).resolve()
    root = weights.parents[2]
    adapter = CF224(weights)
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
            validate_input(path)
            result = {"request_id": body["request_id"], "ok": True, "result": asdict(adapter.predict(path))}
        except (ValueError, OSError, KeyError, TypeError, ProcessFailure):
            result = {"request_id": body.get("request_id"), "ok": False}
        print(json.dumps(result, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
