"""Direct text-to-PDF rendering. No HTML, external assets, scripts or URL resolver are accepted."""

import io
import json
import sys
import textwrap
from datetime import UTC, datetime
from pathlib import Path

import reportlab
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def render_pdf(snapshot: dict, snapshot_sha: str) -> bytes:
    font = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"
    pdfmetrics.registerFont(TTFont("OriginScopeVera", str(font)))
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4, invariant=1, pageCompression=1)
    pdf.setTitle("OriginScope evidence report")
    pdf.setAuthor("OriginScope")
    _width, height = A4
    y, page = height - 48, 1

    def line(text, size=9):
        nonlocal y, page
        # Draw plain text only; no XML/HTML parser or link interpolation.
        clean = "".join(c if c.isprintable() else " " for c in str(text))
        for part in textwrap.wrap(clean, width=95 if size <= 10 else 65, break_long_words=True) or [""]:
            if y < 55:
                pdf.setFont("OriginScopeVera", 8)
                pdf.drawString(45, 32, f"OriginScope / page {page} / not an authenticity certificate")
                pdf.showPage()
                y, page = height - 48, page + 1
                if page > 100:
                    raise ValueError("REPORT_PAGE_LIMIT")
            pdf.setFont("OriginScopeVera", size)
            pdf.drawString(45, y, part)
            y -= size + 5

    analysis = snapshot["analysis"]
    line("OriginScope | Evidence Report", 17)
    line(f"Report {snapshot['report_id']} / revision {snapshot['version']}")
    line(datetime.fromtimestamp(snapshot["created_at"], UTC).isoformat())
    line("Scope: application evidence observations; not a certificate of image authenticity.")
    line(f"Analysis {analysis['analysis_id']} / {analysis['status']}")
    line(f"Original SHA-256: {analysis['original_sha256']}")
    line(f"Analysis configuration SHA-256: {analysis['config_sha256']}")
    line(f"Report snapshot SHA-256: {snapshot_sha}")
    line("The final PDF digest is provided separately in receipt.json, not within this PDF.")
    line(snapshot["privacy"])
    line("Evidence statements", 13)
    for claim in analysis["assessment"]["claims"]:
        line(claim["text"])
        line("Finding references: " + ", ".join(claim["finding_ids"]), 8)
    for limitation in analysis["assessment"]["limitations"]:
        line(limitation)
    line("Module coverage", 13)
    for stage in analysis["stages"]:
        line(f"{stage['name']}: {stage['status']} / {stage.get('reason_code') or 'no operational error'}")
    line("Finding and method records", 13)
    for finding in analysis["findings"]:
        line(f"{finding['claim_type']} / {finding['finding_id']}", 11)
        line(f"Method: {finding['method_id']} / {finding['method_version']}")
        line(f"Input original SHA-256: {finding['input_original_sha256']}")
        line(f"Method configuration SHA-256: {finding['method_configuration_sha256']}")
        line("Value: " + json.dumps(finding["value"], ensure_ascii=False, sort_keys=True))
        for limitation in finding["limitations"]:
            line("Limit: " + limitation)
    line("Frozen methods/configuration", 13)
    line(json.dumps(snapshot["configuration"], ensure_ascii=False, sort_keys=True))
    pdf.setFont("OriginScopeVera", 8)
    pdf.drawString(45, 32, f"OriginScope / page {page} / not an authenticity certificate")
    pdf.save()
    return buffer.getvalue()


if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read(2 * 1024 * 1024 + 1))
    pdf_bytes = render_pdf(payload["snapshot"], payload["snapshot_sha256"])
    sys.stdout.buffer.write(pdf_bytes)
