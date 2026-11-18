"""Bounded PDF subprocess entry point; user text is escaped by the visual renderer."""

import io
import json
import sys

from pypdf import PdfReader

from services.worker.reporting.visual_report import render_pdf as build_pdf


def render_pdf(snapshot, snapshot_sha):
    pdf = build_pdf(snapshot, snapshot_sha)
    reader = PdfReader(io.BytesIO(pdf), strict=True)
    limit = 2 if snapshot.get("reader_policy") == "compact-reader-v1" else 100
    if not 1 <= len(reader.pages) <= limit:
        raise ValueError("REPORT_PAGE_LIMIT")
    if reader.trailer["/Root"].get("/OpenAction") or any(page.get("/Annots") for page in reader.pages):
        raise ValueError("REPORT_ACTIVE_CONTENT")
    return pdf


__all__ = ["render_pdf"]

if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read(2 * 1024 * 1024 + 1))
    sys.stdout.buffer.write(render_pdf(payload["snapshot"], payload["snapshot_sha256"]))
