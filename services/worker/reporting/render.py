"""Human-readable PDF layout. All dynamic text is escaped; no images, active links or external assets."""

import io
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from services.api.app.interpretation import review as build_review


def render_pdf(snapshot: dict, snapshot_sha: str) -> bytes:
    font = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"
    pdfmetrics.registerFont(TTFont("OriginScopeVera", str(font)))
    pdfmetrics.registerFont(TTFont("OriginScopeVeraBold", str(font.with_name("VeraBd.ttf"))))
    buffer = io.BytesIO()
    styles = {
        "body": ParagraphStyle(
            "Body",
            fontName="OriginScopeVera",
            fontSize=9.5,
            leading=14,
            spaceAfter=7,
            textColor=colors.HexColor("#26313B"),
        ),
        "small": ParagraphStyle("Small", fontName="OriginScopeVera", fontSize=8, leading=11, spaceAfter=5),
        "title": ParagraphStyle(
            "Title",
            fontName="OriginScopeVeraBold",
            fontSize=24,
            leading=30,
            spaceAfter=14,
            textColor=colors.HexColor("#163B50"),
        ),
        "h1": ParagraphStyle(
            "Heading",
            fontName="OriginScopeVeraBold",
            fontSize=16,
            leading=21,
            spaceBefore=10,
            spaceAfter=10,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "Subheading",
            fontName="OriginScopeVeraBold",
            fontSize=11,
            leading=16,
            spaceBefore=8,
            spaceAfter=6,
            keepWithNext=True,
        ),
    }

    def p(text, style="body"):
        clean = "".join(c if c.isprintable() else " " for c in str(text))
        return Paragraph(escape(clean), styles[style])

    story = []

    def add(text, style="body"):
        story.append(p(text, style))

    def table(rows, widths):
        cells = [[p(cell, "small") for cell in row] for row in rows]
        result = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
        result.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E5EEF3")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#668294")),
                    ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.HexColor("#D6DEE3")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.append(result)
        story.append(Spacer(1, 12))

    analysis = snapshot["analysis"]
    interpretation = snapshot.get("review") or build_review(analysis["findings"], analysis["stages"])
    findings = {f["finding_id"]: f for f in analysis["findings"]}
    add("OriginScope", "title")
    add("Image evidence review", "h1")
    add(f"Report {snapshot['report_id']}  |  Revision {snapshot['version']}", "small")
    add(
        "Prepared " + datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("%d %B %Y, %H:%M UTC"),
        "small",
    )
    add("This is an evidence review, not a certificate of image authenticity.")
    add(interpretation["headline"], "h1")
    add(interpretation["conclusion"])
    add(
        f"Operational coverage: {interpretation['completed_methods']} of {interpretation['requested_methods']} requested methods completed. This counts completed work, not authenticity or confidence."
    )
    add(
        "Reading order: start with the evidence-weight matrix, compare each interpretation with its alternative viewpoint, then inspect recorded values and the coverage gaps. The technical appendix links every finding to its method and hashes."
    )
    add("How to read the evidence weights", "h2")
    add(interpretation["weighting_rule"])
    table(
        [
            ["Evidence", "Weight for its stated scope", "Scope"],
            *[
                [
                    panel["label"] + ": " + panel["title"],
                    panel["weight"].replace("_", " ").title(),
                    panel["scope"],
                ]
                for panel in interpretation["panels"]
            ],
        ],
        [155, 135, 215],
    )
    add(
        "A high-integrity file can be AI generated. A genuine camera image can have no credentials or metadata. A detector response can be wrong. These distinctions are preserved throughout this report."
    )
    story.append(PageBreak())
    add("Evidence, interpretations and viewpoints", "h1")
    add(interpretation["example_scope"])
    for index, panel in enumerate(interpretation["panels"]):
        panel_start = len(story)
        add(f"{panel['label']}. {panel['title']}", "h2")
        for title, key in (
            ("Observed", "observation"),
            ("What this supports", "meaning"),
            ("Alternative viewpoint", "alternative_view"),
            ("Illustrative example", "example"),
            ("Recommended follow-up", "next_step"),
        ):
            add(f"{title}: {panel[key]}")
        add(
            "Sources: "
            + (", ".join(panel["reference_ids"]) or "Application byte receipt; not a historical-origin claim")
            + " | Finding references: "
            + ", ".join(panel["finding_ids"]),
            "small",
        )
        for finding_id in panel["finding_ids"]:
            if finding_id not in findings:
                raise ValueError("UNRESOLVED_REPORT_PANEL")
        block = story[panel_start:]
        del story[panel_start:]
        story.append(KeepTogether(block))
    add("Observed values in plain units", "h1")
    for finding in analysis["findings"]:
        value = finding["value"]
        if finding["claim_type"] == "METADATA_DECLARED":
            add("Selected editable metadata declarations", "h2")
            fields = value.get("fields", {})
            if fields:
                table([["Field", "Declared value"], *[[key, v] for key, v in fields.items()]], [175, 330])
            else:
                add(
                    "No allowlisted fields were returned. This does not mean the file has no metadata, and it does not establish image origin."
                )
        elif finding["method_id"] == "bounded-raster-diagnostics":
            add("File structure and bounded image statistics", "h2")
            rows = [["Observation", "Value / interpretation"]]
            for key in (
                "format",
                "color_mode",
                "encoded_width",
                "encoded_height",
                "alpha_channel",
                "icc_profile_present",
                "jpeg_chroma_sampling",
                "jpeg_progressive",
                "png_bit_depth",
            ):
                if value.get(key) is not None:
                    rows.append([key.replace("_", " ").capitalize(), str(value[key])])
            stats = value.get("sample_statistics", {})
            for key in (
                "luminance_mean_0_255",
                "luminance_stddev",
                "luminance_entropy_bits",
                "mean_squared_adjacent_difference",
                "near_black_fraction",
                "near_white_fraction",
            ):
                if stats.get(key) is not None:
                    rows.append(
                        [
                            key.replace("_", " ").capitalize(),
                            f"{stats[key]:.5g} (descriptive; no AI-origin threshold)",
                        ]
                    )
            table(rows, [210, 295])
            add("Reading these measurements", "h2")
            add(
                "Luminance mean is average brightness on a 0 (black) to 255 (white) scale. Standard deviation describes brightness spread; it is not a camera-noise estimate."
            )
            add(
                "Entropy describes how varied the sampled gray levels are. Adjacent-difference energy describes changes between neighboring sample pixels. Texture, edges, resizing and compression can influence both."
            )
            add(
                "Near-black/near-white fractions count sample pixels at 0-2 or 253-255 respectively. They describe extreme brightness, not image origin. An ICC profile supplies color-management information; it does not identify a camera."
            )
            add(
                "The raster statistics use at most a 256-pixel longest edge. Edge differences are not a tampering map; entropy is not an AI-generation test."
            )
            if value.get("jpeg_quantization_tables"):
                table(
                    [
                        ["JPEG table", "Range", "Checksum"],
                        *[
                            [key, f"{min(values)} to {max(values)}", value.get("jpeg_tables_sha256", "")]
                            for key, values in value["jpeg_quantization_tables"].items()
                        ],
                    ],
                    [75, 95, 335],
                )
                add(
                    "JPEG tables describe encoding choices. They do not prove camera capture, recompression history or generation."
                )
        elif finding["claim_type"] == "PROCESSING_SENSITIVITY":
            add("Same-image processing sensitivity", "h2")
            table(
                [
                    ["View", "Raw logit", "Sigmoid score", "Change in logit"],
                    *[
                        [
                            row["transform_id"],
                            f"{row['raw_logit']:.6g}",
                            f"{row['sigmoid_score']:.6g}",
                            f"{row['raw_logit_delta']:+.6g}",
                        ]
                        for row in value["rows"]
                    ],
                ],
                [180, 105, 110, 110],
            )
            add(
                f"Unique source images: {value['unique_source_images']}; repeated views: {value['repeated_views']}. No accuracy, independent vote or authenticity probability is implied."
            )
        elif finding["claim_type"] == "PROVENANCE_PRESENCE":
            add("Content Credentials status", "h2")
            table(
                [
                    ["Property", "Recorded outcome"],
                    ["Presence", value.get("presence")],
                    ["Signature / binding", value.get("validation")],
                    ["Signer trust", value.get("trust")],
                    ["Trust policy", value.get("policy_id")],
                ],
                [175, 330],
            )
            for assertion in value.get("assertions", []):
                for action in assertion.get("actions", []):
                    add(
                        f"Declared signed action: {action.get('action', 'unspecified')}; digital source type: {action.get('digitalSourceType', 'not declared')}"
                    )
            add(
                "Action data is a signed declaration only when the claim validates. Its trust status remains as shown above."
            )
    story.append(PageBreak())
    add("Coverage gaps and reviewer questions", "h1")
    add(
        "This inventory distinguishes checks that ran from useful methods that need reference data, a qualified implementation or human review. It is not a claim that every forensic method has been performed."
    )
    table(
        [
            ["Method / question", "Availability", "Reason and consequence"],
            *[
                [gap["method"], gap["status"].replace("_", " "), gap["reason"]]
                for gap in interpretation["coverage_gaps"]
            ],
        ],
        [150, 115, 240],
    )
    for question in interpretation["review_questions"]:
        add("Reviewer question: " + question)
    if snapshot.get("reviewer_note"):
        add("Human reviewer note (unverified statement)", "h2")
        add(
            "The following text was supplied by the report requester. It is not an automatic finding, a validated conclusion or a signed provenance assertion."
        )
        add(snapshot["reviewer_note"])
    if context := snapshot.get("case_context"):
        add("Private case context", "h2")
        add(f"{context['title']} | Case {context['case_id']} | Frozen case version {context['case_version']}")
        add(context["note_scope"], "small")
        for note in context["notes"]:
            add(f"Human note {note['note_id']}, revision {note['revision']} (unverified)", "h2")
            add(note["text"])
    add(snapshot["privacy"])
    story.append(PageBreak())
    add("References and method scope", "h1")
    add(
        "These primary sources explain the methods and their limits. Published benchmark results are not performance measurements of this submitted image or this deployment."
    )
    for ref in sorted(interpretation["references"], key=lambda item: int(item["reference_id"][1:])):
        add(f"[{ref['reference_id']}] {ref['title']}", "h2")
        add(f"{ref['publisher']} | {ref['year']}", "small")
        add(ref["scope"])
        add(ref["url"], "small")
    story.append(PageBreak())
    add("Technical appendix: reproducibility and traceability", "h1")
    for title, digest in (
        ("Original SHA-256", analysis["original_sha256"]),
        ("Analysis configuration SHA-256", analysis["config_sha256"]),
        ("Report snapshot SHA-256", snapshot_sha),
    ):
        add(title, "h2")
        add(digest, "small")
    add(
        "The final PDF digest is stored in the detached receipt.json after rendering. Full structured values, recipes and configuration identities are in report.json; this PDF prioritizes readable interpretation."
    )
    table(
        [
            ["Finding reference", "Method", "Version"],
            *[
                [f"F{index}: {f['finding_id']}", f["method_id"], f["method_version"]]
                for index, f in enumerate(analysis["findings"], 1)
            ],
        ],
        [225, 150, 130],
    )
    add(
        "The interpretation sections explain each method's limits. The JSON retains the complete per-finding limitation text, exact derived-image recipes and all measurement values.",
        "small",
    )
    for f in analysis["findings"]:
        if f["claim_type"] == "MODEL_ORIGIN_SIGNAL":
            for key in (
                "weights_sha256",
                "processor_sha256",
                "source_commit",
                "score_direction",
                "device",
                "precision",
            ):
                if f["value"].get(key) is not None:
                    add(f"{key}: {f['value'][key]}", "small")

    def decorate(canvas, document):
        if document.page > 100:
            raise ValueError("REPORT_PAGE_LIMIT")
        canvas.saveState()
        canvas.setFont("OriginScopeVera", 8)
        canvas.setFillColor(colors.HexColor("#596A75"))
        canvas.drawString(45, 27, "OriginScope / Evidence review / Not an authenticity certificate")
        canvas.drawRightString(A4[0] - 45, 27, str(document.page))
        canvas.restoreState()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=45,
        rightMargin=45,
        topMargin=42,
        bottomMargin=48,
        title="OriginScope image evidence review",
        author="OriginScope",
        pageCompression=1,
    )
    document.build(story, onFirstPage=decorate, onLaterPages=decorate)
    return buffer.getvalue()


if __name__ == "__main__":
    payload = json.loads(sys.stdin.buffer.read(2 * 1024 * 1024 + 1))
    pdf_bytes = render_pdf(payload["snapshot"], payload["snapshot_sha256"])
    sys.stdout.buffer.write(pdf_bytes)
