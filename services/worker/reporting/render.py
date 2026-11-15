"""Bounded PDF subprocess entry point; user text is escaped by the visual renderer."""

import json
import sys

from services.worker.reporting.visual_report import render_pdf

__all__ = ["render_pdf"]

if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read(2 * 1024 * 1024 + 1))
    sys.stdout.buffer.write(render_pdf(payload["snapshot"], payload["snapshot_sha256"]))
