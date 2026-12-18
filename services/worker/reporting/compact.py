"""Two fixed A4 pages with scoped evidence cards and source-linked comparisons."""

import io
import math
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from PIL import Image, ImageChops, ImageEnhance, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from services.api.app.interpretation import review as build_review
from services.api.app.report_validation import validate_links
from services.api.app.verdict import legacy_verdict as build_verdict

from .reader import PALETTE, measurement_cards, picture

INK = "#24221F"
MUTED = "#59554D"
PAPER = "#FAF8F4"
BRONZE = "#896846"
WIDTH, HEIGHT = A4
LEFT, CONTENT = 36, WIDTH - 72


def render_pdf(snapshot, snapshot_sha):
    analysis = snapshot["analysis"]
    review = snapshot.get("review") or build_review(analysis["findings"], analysis["stages"])
    validate_links(analysis, review, require_references=True)
    decision = (
        analysis["assessment"].get("verdict")
        or build_verdict(analysis["findings"], analysis.get("status", "PARTIAL")).model_dump()
    )
    image = picture(snapshot)
    font = Path(reportlab.__file__).parent / "fonts/Vera.ttf"
    pdfmetrics.registerFont(TTFont("CompactSans", str(font)))
    pdfmetrics.registerFont(TTFont("CompactBold", str(font.with_name("VeraBd.ttf"))))
    output = io.BytesIO()
    canvas = Canvas(output, pagesize=A4, pageCompression=1)
    canvas.setTitle("OriginScope - Two-page image evidence report")
    canvas.setAuthor("OriginScope")

    def text(value, x, top, width, height, size=9.2, bold=False, color=INK):
        value = "".join(c if c.isprintable() else " " for c in str(value))
        original, length = value, len(value)
        style = ParagraphStyle(
            "bounded",
            fontName="CompactBold" if bold else "CompactSans",
            fontSize=size,
            leading=size * 1.3,
            textColor=colors.HexColor(color),
        )
        paragraph = Paragraph(escape(value), style)
        _, used = paragraph.wrap(width, height)
        # Clip by text length, never by shrinking the type or flowing to another page.
        while used > height and length > 12:
            length = max(10, int(length * 0.8))
            value = original[:length].rstrip(". ") + "..."
            paragraph = Paragraph(escape(value), style)
            _, used = paragraph.wrap(width, height)
        if used > height:
            raise ValueError("REPORT_TEXT_LAYOUT_LIMIT")
        paragraph.drawOn(canvas, x, top - used)

    def box(x, top, width, height, color="BLUE"):
        ink, fill = PALETTE[color]
        canvas.setFillColor(colors.HexColor(fill))
        canvas.setStrokeColor(colors.HexColor(ink))
        canvas.setLineWidth(1.8 if color == "RED" else 0.6)
        canvas.roundRect(x, top - height, width, height, 5, stroke=1, fill=1)
        return ink

    def photo(value, x, top, width, height):
        canvas.setFillColor(colors.HexColor("#E8E4DD"))
        canvas.rect(x, top - height, width, height, stroke=0, fill=1)
        if value:
            raster = value.copy()
            raster.thumbnail((max(1, int(width * 2)), max(1, int(height * 2))), Image.Resampling.LANCZOS)
            canvas.drawImage(
                ImageReader(raster), x, top - height, width, height, preserveAspectRatio=True, anchor="c"
            )
        else:
            text("Image unavailable", x + 10, top - 12, width - 20, height - 24, color=MUTED)

    def page(number, title):
        canvas.setFillColor(colors.HexColor(PAPER))
        canvas.rect(0, 0, WIDTH, HEIGHT, stroke=0, fill=1)
        canvas.setStrokeColor(colors.HexColor(BRONZE))
        canvas.setLineWidth(1.6)
        canvas.arc(LEFT, HEIGHT - 54, LEFT + 22, HEIGHT - 32, startAng=40, extent=320)
        canvas.setLineWidth(0.8)
        canvas.arc(LEFT + 4, HEIGHT - 50, LEFT + 18, HEIGHT - 36, startAng=40, extent=320)
        canvas.setFillColor(colors.HexColor(BRONZE))
        canvas.circle(LEFT + 18, HEIGHT - 35, 1.3, stroke=0, fill=1)
        text("OriginScope", LEFT + 30, HEIGHT - 34, 170, 24, 14, True)
        text(
            f"Report {snapshot['report_id']} / v{snapshot['version']}",
            LEFT + 205,
            HEIGHT - 36,
            CONTENT - 205,
            13,
            6.7,
            color=MUTED,
        )
        if snapshot.get("case_context"):
            text("Case: " + snapshot["case_context"]["title"], LEFT, HEIGHT - 58, CONTENT, 12, 8, color=MUTED)
        text(title, LEFT, HEIGHT - 76, CONTENT, 32, 20, True)
        canvas.setStrokeColor(colors.HexColor("#D8D0C3"))
        canvas.line(LEFT, 32, WIDTH - LEFT, 32)
        text(f"Private image evidence report | {number} / 2", LEFT, 24, CONTENT, 12, 7, color=MUTED)

    findings = analysis["findings"]
    values = {f["claim_type"]: f["value"] for f in findings}
    provenance = values.get("PROVENANCE_PRESENCE", {})
    metadata = values.get("METADATA_DECLARED")
    technical = next((f["value"] for f in findings if f["method_id"] == "bounded-raster-diagnostics"), {})
    model = values.get("MODEL_ORIGIN_SIGNAL")

    def labels(claim, method=None):
        return (
            ", ".join(
                f"F{i}"
                for i, f in enumerate(findings, 1)
                if f["claim_type"] == claim and (not method or f["method_id"] == method)
            )
            or "No completed finding"
        )

    def sources(finding_labels, refs):
        return finding_labels + " | " + ", ".join(refs)

    page(1, "What does this image tell us?")
    titles = {
        "INCONCLUSIVE": "Origin unresolved",
        "AI_GENERATION_DECLARED": "AI generation declared",
        "AI_EDITING_DECLARED": "AI editing declared",
        "AI_USE_UNVERIFIED": "AI use needs verification",
        "AI_GENERATION_LIKELY": "Likely AI-generated",
        "AI_SIGNAL_REVIEW": "Possibly AI-generated",
        "EVIDENCE_CONFLICT": "Conflicting evidence",
        "CAMERA_CAPTURE_DECLARED": "Camera capture declared",
    }
    verdict_title = titles.get(decision["code"], decision["title"])
    explanations = {
        "INCONCLUSIVE": "The completed checks cannot establish AI generation or camera capture. Pixel measurements and this detector have no validated origin cutoff.",
        "AI_USE_UNVERIFIED": "An editable tag declares AI use. Tags can be changed, so this declaration needs independent corroboration.",
        "CAMERA_CAPTURE_DECLARED": "A trusted signed record declares camera capture. Later editing and the depicted event still need source context.",
    }
    if decision["code"] in ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED"):
        scope = (
            "AI creation"
            if decision["code"] == "AI_GENERATION_DECLARED"
            else "AI editing; camera content may remain"
        )
        signer = (
            "Signer trusted under the local policy."
            if provenance.get("trust") == "TRUSTED_UNDER_POLICY"
            else "Signer NOT trusted under this policy; verify the source."
        )
        explanations[decision["code"]] = "A signed record declares " + scope + ". " + signer
    verdict_top = 726
    ink = box(LEFT, verdict_top, CONTENT, 91, decision["color"])
    text("VERDICT  /  " + verdict_title, LEFT + 13, verdict_top - 11, CONTENT - 26, 27, 15.5, True, ink)
    text(
        explanations.get(decision["code"], decision["explanation"]),
        LEFT + 13,
        verdict_top - 43,
        CONTENT - 26,
        39,
        9.3,
    )

    photo(image, LEFT, 620, 240, 153)
    text("Sanitized display preview. Original bytes preserved.", LEFT, 462, 242, 22, 7.3, color=MUTED)
    x = LEFT + 258
    text("Read the evidence in its scope", x, 619, CONTENT - 258, 28, 11.5, True)
    trust = {
        "TRUSTED_UNDER_POLICY": "Signer trusted under this policy",
        "UNTRUSTED": "Signer NOT trusted",
        "UNASSESSED": "Signer trust not assessed",
    }.get(provenance.get("trust"), "Signer trust not assessed")
    text("Declaration trust: " + trust, x, 584, CONTENT - 258, 32, 9.3, True)
    text(
        "A signature connects a declaration to this file. The declaration still needs its stated scope and signer context. [R1]",
        x,
        546,
        CONTENT - 258,
        48,
        9,
    )
    completed = review.get("completed_methods", 0)
    requested = review.get("requested_methods", len(analysis.get("stages", [])))
    text(f"Completed checks: {completed} / {requested}", x, 489, CONTENT - 258, 18, 9, True)
    text(
        datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("Checked %d %b %Y, %H:%M UTC"),
        x,
        470,
        CONTENT - 258,
        18,
        7.5,
        color=MUTED,
    )

    declaration_color = (
        decision["color"]
        if decision["code"].startswith("AI_")
        else "BLUE"
        if "CAPTURE" in decision["code"]
        else "GRAY"
    )
    declaration = verdict_title if declaration_color != "GRAY" else "None established"
    if not provenance and decision["code"] == "INCONCLUSIVE":
        declaration = "Not assessed"
    signed_status = (
        "Signature matches file"
        if provenance.get("validation") == "VALID"
        else "Validation failed"
        if provenance.get("validation") == "INVALID"
        else "No record found"
        if provenance.get("presence") == "ABSENT"
        else "Not assessed"
    )
    cards = [
        (
            "AI / capture declaration",
            declaration,
            "Declared source history; corroborate its scope.",
            declaration_color,
            sources(
                ", ".join(
                    f"F{i}" for i, f in enumerate(findings, 1) if f["finding_id"] in decision["finding_ids"]
                )
                or ", ".join(
                    f"F{i}"
                    for i, f in enumerate(findings, 1)
                    if f["claim_type"] in ("PROVENANCE_PRESENCE", "METADATA_DECLARED")
                )
                or "No completed finding",
                decision["reference_ids"],
            ),
        ),
        (
            "Signed history",
            signed_status,
            trust + ".",
            "GREEN"
            if provenance.get("validation") == "VALID"
            else "AMBER"
            if provenance.get("validation") == "INVALID"
            else "GRAY",
            sources(labels("PROVENANCE_PRESENCE"), ["R1"]),
        ),
        (
            "Camera / software tags",
            f"{len(metadata.get('fields', {}))} selected fields" if metadata is not None else "Unavailable",
            "Editable tags can be removed or copied.",
            "AMBER"
            if decision["code"] == "AI_USE_UNVERIFIED"
            else "BLUE"
            if metadata is not None
            else "GRAY",
            sources(labels("METADATA_DECLARED"), ["R4", "R7"]),
        ),
        (
            "Experimental detector",
            f"{model['sigmoid_score']:.3g} / 1" if model else "Unavailable",
            {"STRONG": "Strong AI response (development band).", "ELEVATED": "Elevated AI response (development band).",
             "WEAK": "Weak AI response (development band).", "LOW": "Low response; does not prove camera capture."
             }.get(decision.get("detector_band"), "Uncalibrated response. No validated origin cutoff."),
            "RED" if decision.get("detector_band") in ("STRONG", "ELEVATED") else "AMBER" if model else "GRAY",
            sources(labels("MODEL_ORIGIN_SIGNAL"), ["R2", "R3"]),
        ),
        (
            "Original file integrity",
            "Stored bytes match" if "BYTE_INTEGRITY" in values else "Unavailable",
            "Checks file handling since upload.",
            "GREEN" if "BYTE_INTEGRITY" in values else "GRAY",
            sources(labels("BYTE_INTEGRITY"), ["R13"]),
        ),
        (
            "Pixel / processing checks",
            "Pixels measured" if technical else "Unavailable",
            "Detail and compression describe processing context.",
            "BLUE" if technical else "GRAY",
            sources(labels("FILE_STRUCTURAL", "bounded-raster-diagnostics"), ["R5", "R8"]),
        ),
    ]
    text("Evidence grid", LEFT, 427, CONTENT, 22, 12, True)
    cell_width = (CONTENT - 20) / 3
    for index, (name, value, detail, color, refs) in enumerate(cards):
        cx = LEFT + (index % 3) * (cell_width + 10)
        top = 397 - (index // 3) * 117
        ink = box(cx, top, cell_width, 106, color)
        text(name, cx + 9, top - 9, cell_width - 18, 23, 9, True)
        text(value, cx + 9, top - 33, cell_width - 18, 29, 11.2, True, ink)
        text(detail, cx + 9, top - 64, cell_width - 18, 25, 8.1)
        text(refs, cx + 9, top - 92, cell_width - 18, 12, 6.5, color=MUTED)
    text(
        "Red = signed AI declaration. Amber = review. Green = named check passed. Blue = context. Gray = unavailable.",
        LEFT,
        158,
        CONTENT,
        27,
        8.5,
    )
    text("Next step", LEFT, 121, CONTENT, 18, 10, True)
    text(
        "Check the original source and signer history. A camera photo may lose metadata when shared; an AI image may carry copied tags. [R1, R4]",
        LEFT,
        99,
        CONTENT,
        29,
        9,
    )
    text(
        "This is an evidence review, not a certificate of image authenticity.",
        LEFT,
        64,
        CONTENT,
        12,
        7.5,
        color=MUTED,
    )
    text("Original SHA-256: " + analysis["original_sha256"], LEFT, 49, CONTENT, 12, 6.8, color=MUTED)
    canvas.showPage()

    page(2, "How this image behaves")
    # The illustration is derived only from the validated embedded display preview.
    if image:
        crop = ImageOps.fit(image, (240, 150), method=Image.Resampling.LANCZOS)
        encoded = io.BytesIO()
        crop.save(encoded, format="JPEG", quality=35, subsampling=2)
        with Image.open(io.BytesIO(encoded.getvalue())) as opened:
            compressed = opened.convert("RGB")
        difference = ImageEnhance.Brightness(ImageChops.difference(crop, compressed)).enhance(8)
        for index, (label, value) in enumerate(
            zip(
                ("Display-preview area", "JPEG Q35 copy", "Changes brightened x8"),
                (crop, compressed, difference),
                strict=True,
            )
        ):
            px = LEFT + index * (CONTENT + 9) / 3
            text(label, px, 733, (CONTENT - 18) / 3, 14, 8.3, True)
            photo(value, px, 714, (CONTENT - 18) / 3, 76)
    else:
        text("Display-preview comparison unavailable.", LEFT, 714, CONTENT, 30, 9)
    text(
        "Same preview area, JPEG Q35 / 4:2:0. This shows encoding changes, not AI locations. [R5]",
        LEFT,
        631,
        CONTENT,
        18,
        7.6,
        color=MUTED,
    )
    text("Camera photos and AI images can overlap on every scale below.", LEFT, 606, CONTENT, 19, 9.3, True)
    metrics = measurement_cards(analysis)
    reference_ids = {r["reference_id"] for r in review["references"]}
    if not {"R1", "R2", "R3", "R4", "R5", "R7", "R8", "R10", "R13"} <= reference_ids:
        raise ValueError("UNRESOLVED_REPORT_REFERENCE")
    metric_width = (CONTENT - 10) / 2
    for index, metric in enumerate(metrics):
        mx = LEFT + (index % 2) * (metric_width + 10)
        top = 578 - (index // 2) * 104
        box(mx, top, metric_width, 96, "BLUE" if metric["value"] != "Unavailable" else "GRAY")
        text(metric["title"], mx + 9, top - 7, metric_width - 93, 14, 9.2, True)
        text(
            ",".join(metric["findings"]) + " | " + "/".join(metric["references"]),
            mx + metric_width - 82,
            top - 8,
            73,
            11,
            6.4,
            color=MUTED,
        )
        text(metric["value"], mx + 9, top - 24, metric_width - 18, 21, 15, True)
        text(metric["units"], mx + 9, top - 45, metric_width - 18, 12, 7.1, color=MUTED)
        maximum, raw = metric["maximum"], metric["raw"]
        if maximum and isinstance(raw, (int, float)) and math.isfinite(raw):
            canvas.setFillColor(colors.HexColor("#D4DFE8"))
            canvas.rect(mx + 9, top - 60, metric_width - 18, 3, stroke=0, fill=1)
            canvas.setFillColor(colors.HexColor(PALETTE["BLUE"][0]))
            canvas.rect(
                mx + 9, top - 60, (metric_width - 18) * max(0, min(raw / maximum, 1)), 3, stroke=0, fill=1
            )
        cells = metric.get("cells", [])
        if cells:
            maximum_cell = max((c["residual_rms"] or 0 for c in cells), default=0) or 1
            for cell in cells:
                amount = (cell["residual_rms"] or 0) / maximum_cell
                canvas.setFillColor(
                    colors.Color(0.92 - 0.55 * amount, 0.95 - 0.4 * amount, 0.98 - 0.2 * amount)
                )
                canvas.rect(
                    mx + metric_width - 43 + cell["column"] * 8,
                    top - 46 - cell["row"] * 5,
                    7,
                    4,
                    stroke=0,
                    fill=1,
                )
        text("Camera: " + metric["camera"], mx + 9, top - 64, metric_width - 18, 12, 8.7)
        text("AI: " + metric["ai"], mx + 9, top - 77, metric_width - 18, 12, 8.7)
        # Finding and reference IDs are resolved before any drawing.
    text(
        "Context only; no validated camera/AI bands. The native-center detail grid is not a camera sensor fingerprint or a tampering map.",
        LEFT,
        158,
        CONTENT,
        23,
        7.5,
        color=MUTED,
    )

    notes = []
    if snapshot.get("reviewer_note"):
        notes.append(snapshot["reviewer_note"])
    notes.extend(n["text"] for n in (snapshot.get("case_context") or {}).get("notes", []))
    if notes:
        text("Human reviewer note (unverified statement)", LEFT, 129, CONTENT, 14, 8.2, True)
        text(" | ".join(notes[:2]), LEFT, 114, CONTENT, 24, 8.1)
        if len(notes) > 2 or sum(map(len, notes)) > 150:
            text(
                "Note excerpts shown. Complete notes remain in report.json.",
                LEFT,
                88,
                CONTENT,
                11,
                7,
                color=MUTED,
            )
    else:
        text(
            "Hypothetical example: a plain photographed wall and a generated wall can both have low contrast.",
            LEFT,
            128,
            CONTENT,
            23,
            8.3,
        )
    text(
        "References and method scope / full citations, finding IDs and complete notes in report.json",
        LEFT,
        74,
        CONTENT,
        11,
        7.5,
        True,
    )
    text(
        "[R1] C2PA; [R4,R7] editable metadata / IPTC; [R13] NIST SHA-256. [R2,R3] Park & Owens / Ojha et al., detector studies; [R5] Pillow JPEG; [R8] Grommelt et al., JPEG biases; [R10] Binghamton camera fingerprints.",
        LEFT,
        61,
        CONTENT,
        21,
        6.8,
        color=MUTED,
    )
    # The JSON retains full citations, every finding, exact recipes and complete notes.
    canvas.showPage()
    canvas.save()
    return output.getvalue()
