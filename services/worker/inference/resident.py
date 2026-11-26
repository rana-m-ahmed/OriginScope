"""Bounded serial JSON transport to a resident native-runtime child. No network or shell dispatch."""

import json
import os
import queue
import subprocess
import threading
import time
import weakref

from services.worker.processes import ProcessFailure


def bounded_timeout(timeout, deadline):
    if deadline is None:
        return timeout
    remaining = deadline - time.perf_counter()
    if remaining <= 0:
        raise ProcessFailure("MODEL_DEADLINE_EXCEEDED")
    return min(timeout, remaining)


def cleanup(process, threads):
    if process.poll() is None:
        try:
            process.kill()
        except OSError:
            pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
    for thread in threads:
        thread.join(timeout=1)
    for stream in (process.stdin, process.stdout, process.stderr):
        if stream:
            try:
                stream.close()
            except (OSError, ValueError):
                pass


class ResidentChannel:
    def __init__(self, command, *, startup_timeout=60, request_timeout=30, max_output=16384):
        self.command = command
        self.startup_timeout, self.request_timeout, self.max_output = (
            startup_timeout,
            request_timeout,
            max_output,
        )
        self.lock, self.sequence = threading.RLock(), 0
        self.process, self.finalizer = None, None
        self.metadata = self.start()

    def start(self, *, deadline=None):
        bounded_timeout(self.startup_timeout, deadline)
        process = subprocess.Popen(
            self.command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        responses, state = queue.Queue(maxsize=2), {"fault": None}
        limit = self.max_output

        def output():
            try:
                while line := process.stdout.readline(limit + 1):
                    if len(line) > limit:
                        state["fault"] = "MODEL_OUTPUT_LIMIT"
                        process.kill()
                        break
                    responses.put_nowait(line)
            except (OSError, ValueError, queue.Full):
                state["fault"] = "MODEL_PROTOCOL_ERROR"
                if process.poll() is None:
                    process.kill()
            finally:
                try:
                    responses.put_nowait(None)
                except queue.Full:
                    pass

        def errors():
            count = 0
            try:
                while chunk := process.stderr.read(1024):
                    count += len(chunk)
                    if count > 8192:
                        state["fault"] = "MODEL_OUTPUT_LIMIT"
                        process.kill()
                        break
            except (OSError, ValueError):
                pass

        threads = [threading.Thread(target=output, daemon=True), threading.Thread(target=errors, daemon=True)]
        for thread in threads:
            thread.start()
        self.process, self.responses, self.state = process, responses, state
        self.finalizer = weakref.finalize(self, cleanup, process, threads)
        try:
            ready = self.receive(bounded_timeout(self.startup_timeout, deadline))
            if ready.get("ready") is not True:
                raise ProcessFailure("MODEL_START_FAILED")
            return ready.get("model")
        except BaseException:
            self.close()
            raise

    def receive(self, timeout):
        try:
            line = self.responses.get(timeout=timeout)
        except queue.Empty as exc:
            raise ProcessFailure("MODEL_TIMEOUT") from exc
        if self.state["fault"]:
            raise ProcessFailure(self.state["fault"])
        if line is None:
            raise ProcessFailure("MODEL_RUNTIME_STOPPED")
        try:
            payload = json.loads(line)
            if not isinstance(payload, dict):
                raise TypeError("Invalid response")
            return payload
        except (ValueError, TypeError) as exc:
            raise ProcessFailure("MODEL_PROTOCOL_ERROR") from exc

    def request(self, body, *, deadline=None):
        with self.lock:
            bounded_timeout(self.request_timeout, deadline)
            if self.process is None or self.process.poll() is not None:
                self.close()
                self.metadata = self.start(deadline=deadline)
            self.sequence += 1
            request = json.dumps({**body, "request_id": self.sequence}, allow_nan=False).encode() + b"\n"
            if len(request) > 4096:
                raise ProcessFailure("MODEL_INPUT_LIMIT")
            try:
                timeout = bounded_timeout(self.request_timeout, deadline)
                self.process.stdin.write(request)
                self.process.stdin.flush()
                result = self.receive(timeout)
                if type(result.get("request_id")) is not int or result["request_id"] != self.sequence:
                    raise ProcessFailure("MODEL_PROTOCOL_ERROR")
                if result.get("ok") is not True:
                    raise ProcessFailure("MODEL_EXECUTION_FAILED")
                return result["result"]
            except (OSError, KeyError, ValueError, ProcessFailure) as exc:
                self.close()
                if isinstance(exc, ProcessFailure):
                    raise
                raise ProcessFailure("MODEL_PROTOCOL_ERROR") from exc

    def close(self):
        with self.lock:
            if self.finalizer and self.finalizer.alive:
                self.finalizer()
            self.finalizer, self.process = None, None
