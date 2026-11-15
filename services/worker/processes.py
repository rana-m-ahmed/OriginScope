"""Bounded child-process transport for parsers. This is not a complete OS security sandbox."""

import os
import subprocess
import threading


class ProcessFailure(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def run_bounded(
    command: list[str], *, timeout: float = 20, max_output: int = 262144, stdin: bytes | None = None
) -> bytes:
    overflow = threading.Event()
    output = bytearray()
    with subprocess.Popen(
        command,
        stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    ) as process:

        def drain(stream, limit, collect):
            while chunk := stream.read(4096):
                if len(collect) + len(chunk) > limit:
                    overflow.set()
                    process.kill()
                    break
                collect.extend(chunk)

        errors = bytearray()
        threads = [
            threading.Thread(target=drain, args=(process.stdout, max_output, output), daemon=True),
            threading.Thread(target=drain, args=(process.stderr, 8192, errors), daemon=True),
        ]
        for thread in threads:
            thread.start()

        def send():
            try:
                process.stdin.write(stdin)
                process.stdin.close()
            except (BrokenPipeError, OSError):
                pass

        if stdin is not None:
            writer = threading.Thread(target=send, daemon=True)
            threads.append(writer)
            writer.start()
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            process.kill()
            process.wait()
            raise ProcessFailure("PARSER_TIMEOUT") from exc
        finally:
            for thread in threads:
                thread.join(timeout=2)
        if overflow.is_set():
            raise ProcessFailure("PARSER_OUTPUT_LIMIT")
        if process.returncode:
            raise ProcessFailure("PARSER_FAILED")
    return bytes(output)
