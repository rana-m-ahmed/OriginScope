"""Reformat retained frozen QA evidence into new compact artifacts without rerunning or relabeling it."""

import hashlib
import io
import json
import sys
from pathlib import Path

from pypdf import PdfReader

from services.api.app.interpretation import review
from services.api.app.report_validation import render_request
from services.worker.processes import run_bounded


def run():
    output = Path(".data/compact-reports-20261117")
    output.mkdir(parents=True, exist_ok=True)
    sources = sorted(Path(".data/report-upgrade-20261116/reports").glob("*/report.json"))
    if not sources:
        raise SystemExit(
            "The retained owned/labelled development snapshots are required for this local QA command."
        )
    sources.append(Path("docs/implementation_reports/sample-consumer-report/report.json"))
    receipts = []
    for source in sources:
        snapshot = json.loads(source.read_bytes())
        # This is a new presentation of frozen findings, not a new image analysis.
        snapshot["schema_version"] = "report-v5"
        snapshot["reader_policy"] = "compact-reader-v1"
        snapshot["review"] = review(snapshot["analysis"]["findings"], snapshot["analysis"]["stages"])
        snapshot["analysis"]["assessment"]["review"] = snapshot["review"]
        raw = json.dumps(snapshot, ensure_ascii=False, sort_keys=True).encode()
        digest = hashlib.sha256(raw).hexdigest()
        pdf = run_bounded(
            [sys.executable, "-m", "services.worker.reporting.render"],
            stdin=render_request(raw, digest),
            timeout=25,
            max_output=4 * 1024 * 1024,
        )
        reader = PdfReader(io.BytesIO(pdf), strict=True)
        text = " ".join(p.extract_text() for p in reader.pages)
        assert len(reader.pages) == 2
        assert all(len(p.extract_text()) > 500 for p in reader.pages)
        assert "Camera:" in text and "AI:" in text and "Evidence grid" in text
        assert not any(p.get("/Annots") for p in reader.pages)
        folder = output / source.parent.name
        folder.mkdir(exist_ok=True)
        (folder / "report.pdf").write_bytes(pdf)
        (folder / "report.json").write_bytes(raw)
        row = {
            "source": source.parent.name,
            "pages": len(reader.pages),
            "pdf_sha256": hashlib.sha256(pdf).hexdigest(),
            "snapshot_sha256": digest,
            "bytes": len(pdf),
            "verdict": snapshot["analysis"]["assessment"].get("verdict", {}).get("code"),
        }
        receipts.append(row)
        print(json.dumps(row), flush=True)
    (output / "verification.json").write_text(
        json.dumps(
            {
                "scope": "Presentation/regression QA on frozen prior development findings. No new accuracy evidence or fitted reference bands.",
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
