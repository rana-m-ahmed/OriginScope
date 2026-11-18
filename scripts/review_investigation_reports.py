"""Presentation QA on frozen development findings; never new model accuracy evidence."""

import hashlib
import io
import json
import sys
from pathlib import Path

from pypdf import PdfReader

from services.api.app.interpretation import review
from services.api.app.report_document import build_document
from services.api.app.report_validation import render_request
from services.worker.processes import run_bounded


def run():
    output = Path(".data/report-reader-20261118/renders")
    output.mkdir(parents=True, exist_ok=True)
    sources = sorted(Path(".data/report-upgrade-20261116/reports").glob("*/report.json"))
    if not sources:
        raise SystemExit("Retained rights-documented QA snapshots are required.")
    sources += [
        Path("docs/implementation_reports/sample-consumer-report/report.json"),
        Path(".data/editorial-live-qa/report.json"),
    ]
    receipts = []
    for path in sources:
        snapshot = json.loads(path.read_bytes())
        snapshot.update(schema_version="report-v6", reader_policy="investigation-reader-v1")
        snapshot["review"] = review(snapshot["analysis"]["findings"], snapshot["analysis"]["stages"])
        snapshot["analysis"]["assessment"]["review"] = snapshot["review"]
        snapshot["reader_document"] = build_document(snapshot).model_dump()
        raw = json.dumps(snapshot, ensure_ascii=False, sort_keys=True).encode()
        digest = hashlib.sha256(raw).hexdigest()
        pdf = run_bounded(
            [sys.executable, "-m", "services.worker.reporting.render"],
            stdin=render_request(raw, digest),
            timeout=25,
            max_output=4 * 1024 * 1024,
        )
        reader = PdfReader(io.BytesIO(pdf), strict=True)
        assert 2 <= len(reader.pages) <= 5
        assert all(len(p.extract_text()) > 300 for p in reader.pages)
        assert all(not p.get("/Annots") for p in reader.pages)
        assert reader.pages[0].images
        folder = output / path.parent.name
        folder.mkdir(exist_ok=True)
        (folder / "report.pdf").write_bytes(pdf)
        (folder / "report.json").write_bytes(raw)
        row = {
            "source": path.parent.name,
            "pages": len(reader.pages),
            "pdf_sha256": hashlib.sha256(pdf).hexdigest(),
            "snapshot_sha256": digest,
            "bytes": len(pdf),
        }
        receipts.append(row)
        print(json.dumps(row), flush=True)
    (output.parent / "render-verification.json").write_text(
        json.dumps(
            {
                "scope": "Presentation QA on frozen development findings. No new accuracy evidence.",
                "reports": receipts,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )


if __name__ == "__main__":
    run()
