"""Flowing editorial PDF, using the same frozen reader document as the web viewer."""

import io
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from services.api.app.report_document import snapshot_document

from .reader import picture

ROOT = Path(__file__).resolve().parents[3]
THEME = json.loads((ROOT / "packages/report-theme/tokens.json").read_bytes())
WIDTH = 504
REVISED_THEME = json.loads((ROOT / "packages/report-theme/tokens-v2.json").read_bytes())
FIELD_THEME = json.loads((ROOT / "packages/report-theme/tokens-v3.json").read_bytes())
ASSESSMENT_NOTICE = "Automated assessment. It cannot prove how this image was made."


class Exhibit(Flowable):
    def __init__(self, item, revised=False, palette=None, serif="ReportSerif"):
        super().__init__()
        self.palette = palette or (REVISED_THEME if revised else THEME)
        self.item, self.width = item, WIDTH
        self.revised = revised
        self.serif = serif
        self.height = 174 if item.kind == "processing" else 140 if item.kind == "detail" else 146
        if revised:
            if item.kind == "processing":
                self.height = 42 + 22 * len(item.responses)
            elif item.kind == "regions":
                self.height = 32 + 18 * len(item.regions or [])
            elif item.kind == "coverage":
                self.height = 112

    def draw(self):
        c, item = self.canv, self.item
        c.setFont("ReportSans", 10)
        palette = self.palette
        c.setFillColor(colors.HexColor(palette["ink"]))
        if item.kind == "regions":
            maximum = max((r.detail for r in item.regions), default=0) or 1
            left, span, bottom = 105, 330, 21
            c.drawString(0, 5, "Relative to the highest detail reading in this image")
            for i, row in enumerate(item.regions):
                y = bottom + (len(item.regions) - i - 1) * 18
                c.drawString(0, y + 2, row.label)
                c.setFillColor(colors.HexColor(palette["surface"]))
                c.rect(left, y, span, 9, fill=1, stroke=0)
                c.setFillColor(colors.HexColor(palette["accent"]))
                c.rect(left, y, row.detail / maximum * span, 9, fill=1, stroke=0)
                c.setFillColor(colors.HexColor(palette["ink"]))
                c.drawRightString(WIDTH, y + 2, f"{row.detail:.2f}")
        elif item.kind == "processing" and self.revised:
            baseline = item.responses[0].score
            deltas = [row.score - baseline for row in item.responses]
            maximum = max(map(abs, deltas)) or 1
            center, span = 277, 154
            c.setStrokeColor(colors.HexColor(palette["line"]))
            c.line(center, 22, center, self.height - 3)
            c.drawCentredString(center, 5, "0 change")
            for i, (row, delta) in enumerate(zip(item.responses, deltas, strict=True)):
                y = self.height - 14 - i * 22
                c.drawString(0, y - 3, row.label)
                c.setStrokeColor(colors.HexColor(palette["accent"]))
                x = center + delta / maximum * span
                c.line(center, y, x, y)
                c.circle(x, y, 3, fill=1, stroke=0)
                c.drawRightString(WIDTH, y - 3, f"{delta:+.3g}" if delta else "0")
        elif item.kind == "processing":
            left, span, top = 122, 320, 143
            for value in (0, 0.25, 0.5, 0.75, 1):
                x = left + value * span
                c.setStrokeColor(colors.HexColor(THEME["line"]))
                c.line(x, 22, x, top + 8)
                c.drawCentredString(x, 5, f"{value:g}")
            for i, row in enumerate(item.responses):
                y = top - i * 32
                c.drawString(0, y - 3, row.label)
                c.setFillColor(colors.HexColor(THEME["accent"]))
                c.circle(left + row.score * span, y, 4, fill=1, stroke=0)
                c.setFillColor(colors.HexColor(THEME["ink"]))
                c.drawRightString(WIDTH, y - 3, f"{row.score:.3g}")
        elif item.kind == "coverage":
            g = item.coverage
            diagram_height = 82 if self.revised else 105
            scale = min(310 / g.width, diagram_height / g.height)
            w, h = g.width * scale, g.height * scale
            x, y = (310 - w) / 2, 22 + (diagram_height - h) / 2
            c.setFillColor(colors.HexColor(palette["surface"]))
            c.setStrokeColor(colors.HexColor(palette["muted"]))
            c.rect(x, y, w, h, fill=1, stroke=1)
            c.setStrokeColor(colors.HexColor(palette["accent"]))
            c.setLineWidth(2)
            c.rect(
                x + g.x * scale,
                y + h - (g.y + g.crop_height) * scale,
                g.crop_width * scale,
                g.crop_height * scale,
                fill=0,
                stroke=1,
            )
            c.setFillColor(colors.HexColor(palette["ink"]))
            c.setFont(self.serif, 27)
            c.drawString(340, 72, f"{g.fraction:.0%}")
            c.setFont("ReportSans", 10)
            c.drawString(340, 53, "of the frame" if self.revised else "geometric frame area")
            c.drawString(340, 34, f"{g.width:g} x {g.height:g} px")
            if not self.revised:
                c.drawString(0, 0, "Outlined: center crop / encoded orientation")
        else:
            maximum = max((max(b.x, b.y, b.diagonal) for b in item.bands), default=1) or 1
            shades = [THEME["accent"], THEME["ink"], "#75818A"]
            for i, band in enumerate(item.bands):
                x = 48 + i * 157
                for j, value in enumerate((band.x, band.y, band.diagonal)):
                    height = 60 * value / maximum
                    c.setFillColor(colors.HexColor(shades[j]))
                    c.rect(x + j * 24, 31, 17, height, fill=1, stroke=0)
                    c.setFillColor(colors.HexColor(THEME["ink"]))
                    c.setFont("ReportSans", 8.5)
                    label = (
                        f"{value / 1_000_000:.2g}M"
                        if value >= 1_000_000
                        else f"{value / 1000:.2g}k"
                        if value >= 1000
                        else f"{value:.0f}"
                        if value >= 10
                        else f"{value:.2g}"
                    )
                    c.drawCentredString(x + j * 24 + 8.5, 35 + height, label)
                c.setFont("ReportSans", 10)
                c.drawString(x + 16, 13, band.label)
            c.drawString(0, 125, f"Mean square coefficient / shared scale 0 to {maximum:.3g}")
            c.drawString(0, 0, "Within each group: X direction / Y direction / diagonal")


class Preview(Flowable):
    width, height = WIDTH, 224

    def __init__(self, image, revised=False, surface=None, width=WIDTH, height=None):
        super().__init__()
        self.width = width
        self.height = height or (276 if revised else 224)
        self.surface = surface or (REVISED_THEME if revised else THEME)["surface"]
        self.spaceAfter = 6
        self.image = image.copy()
        self.image.thumbnail((2 * self.width, 2 * self.height))

    def draw(self):
        self.canv.setFillColor(colors.HexColor(self.surface))
        self.canv.rect(0, 0, self.width, self.height, stroke=0, fill=1)
        self.canv.drawImage(
            ImageReader(self.image),
            0,
            0,
            width=self.width,
            height=self.height,
            preserveAspectRatio=True,
            anchor="c",
        )


class NumberedCanvas(Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        count = len(self.pages)
        for state in self.pages:
            self.__dict__.update(state)
            self.setFillColor(colors.HexColor(THEME["muted"]))
            self.setFont("ReportSans", 9)
            self.drawString(45, 27, "OriginScope / Private image evidence")
            self.drawRightString(550, 27, f"{self._pageNumber} / {count}")
            super().showPage()
        super().save()


def render_pdf(snapshot, snapshot_sha):
    document = snapshot_document(snapshot)
    revised = document.policy in ("investigation-reader-v2", "investigation-reader-v3", "investigation-reader-v4")
    fieldbook = snapshot.get("schema_version") == "report-v10"
    palette = FIELD_THEME if fieldbook else REVISED_THEME if revised else THEME
    image = picture(snapshot)
    if image is None:
        raise ValueError("REPORT_IMAGE_REQUIRED")
    fonts = ROOT / "apps/web/public/report-fonts"
    for name, file in [
        ("ReportSans", "SourceSans3-Regular.ttf"),
        ("ReportBold", "SourceSans3-Semibold.ttf"),
        ("ReportSerif", "SourceSans3-Semibold.ttf" if revised and not fieldbook else "SourceSerif4-Semibold.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    styles = {
        "body": ParagraphStyle(
            "body",
            fontName="ReportSans",
            fontSize=11.5,
            leading=15.5,
            textColor=colors.HexColor(palette["ink"]),
            spaceAfter=6,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="ReportSans",
            fontSize=9.5,
            leading=12.5,
            textColor=colors.HexColor(palette["muted"]),
            spaceAfter=7,
        ),
        "heading": ParagraphStyle(
            "heading",
            fontName="ReportSerif",
            fontSize=18,
            leading=23,
            textColor=colors.HexColor(palette["ink"]),
            spaceAfter=12,
        ),
        "result": ParagraphStyle(
            "result",
            fontName="ReportSerif",
            fontSize=34 if fieldbook else 28,
            leading=38 if fieldbook else 32,
            textColor=colors.HexColor(
                palette["ink"] if revised else palette.get(document.tone, palette["ink"])
            ),
            spaceAfter=9,
        ),
        "label": ParagraphStyle(
            "label",
            fontName="ReportBold",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor(palette["ink"]),
            spaceAfter=5,
        ),
    }

    def p(text, style="body"):
        return Paragraph(escape(str(text)), styles[style])

    def refs(item):
        return "Sources " + ", ".join(item.reference_ids)

    def heading(title):
        return [p(title, "heading")]

    result = [
        p("Image origin assessment" if revised else "IMAGE EVIDENCE REPORT", "label"),
        p(document.title, "result"),
        p(document.explanation),
        p(document.trust, "label" if revised else "caption"),
    ]
    if fieldbook:
        background = palette["declarationSurface" if document.tone == "red" else "reviewSurface"]
        preview = Preview(image, revised, palette["surface"], width=219, height=192)
        result.extend([Spacer(1, 9), p("Next action", "label"), p(document.next_step)])
        photo = [preview, p("Display copy of the inspected image.", "caption")]
        lead = Table([[result, photo]], colWidths=[261, WIDTH - 261])
        lead.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (0, 0), colors.HexColor(background)),
            ("LINEBEFORE", (0, 0), (0, 0), 3, colors.HexColor(palette[document.tone])),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))
        story = [lead, Spacer(1, 26), p("What we found", "heading")]
    elif revised:
        surface, edge = palette["surface"], palette["accent"]
        if document.policy in ("investigation-reader-v3", "investigation-reader-v4"):
            surface = palette["declarationSurface" if document.tone == "red" else "reviewSurface"]
            edge = palette[document.tone]
        result_panel = Table([[result]], colWidths=[WIDTH])
        result_panel.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(surface)),
                    ("LINEBEFORE", (0, 0), (-1, -1), 3, colors.HexColor(edge)),
                    ("LEFTPADDING", (0, 0), (-1, -1), 16),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                    ("TOPPADDING", (0, 0), (-1, -1), 14),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        result = [result_panel, Spacer(1, 12), p("Next action", "label"), p(document.next_step)]
    if not fieldbook:
        story = [
            *result,
            Spacer(1, 8),
            Preview(image, revised, palette["surface"]),
            p("Sanitized display preview. Original bytes preserved.", "caption"),
            Spacer(1, 10),
            p("What we found" if revised else "What supports this result", "heading"),
        ]
    for i, row in enumerate(document.evidence[:5 if fieldbook else 3], 1):
        if fieldbook:
            table = Table(
                [[[p(row.title, "label"), p(row.status, "caption")], p(row.interpretation)]],
                colWidths=[187, WIDTH - 187],
            )
        else:
            table = Table(
                [
                    [
                        p(f"0{i}", "heading") if not revised else "",
                        [
                            p(row.title + " / " + row.status, "label"),
                            *([p(row.interpretation), p(refs(row), "caption")] if not revised else []),
                        ],
                    ]
                ],
                colWidths=[0, WIDTH] if revised else [36, WIDTH - 36],
            )
        table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEABOVE", (0, 0), (-1, -1), 0.5, colors.HexColor(palette["line"] if fieldbook else THEME["line"])),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(KeepTogether([table]))
    if not revised:
        story += [Spacer(1, 8), p("Next action", "label"), p(document.next_step)]
    deep = any(e.kind == "processing" for e in document.exhibits)
    story += [PageBreak()] + heading(
        "What the checks show" if deep else "Evidence and supporting observations"
    )
    exhibits = [e for e in document.exhibits if e.kind in ("processing", "coverage", "regions")]
    for i, exhibit in enumerate(exhibits, 1):
        story += [
            KeepTogether(
                [
                    p(exhibit.title if revised else f"EXHIBIT {i:02d} / " + exhibit.title, "label"),
                    Exhibit(exhibit, revised, palette),
                    p(exhibit.caption + " " + refs(exhibit), "caption"),
                    Spacer(1, 12),
                ]
            )
        ]
    if deep:
        if len(exhibits) > 1:
            story += [PageBreak()] + heading("Supporting observations")
        for exhibit in document.exhibits:
            if exhibit.kind == "detail" and not revised:
                story += [
                    KeepTogether(
                        [
                            p(exhibit.title, "label"),
                            Exhibit(exhibit),
                            p(exhibit.caption + " " + refs(exhibit), "caption"),
                        ]
                    )
                ]
    elif not document.deep_requested and not revised:
        story.append(p("Deep processing check not requested.", "caption"))
    elif document.deep_requested:
        story.append(
            p("Deep processing check did not complete; no response chart was substituted.", "caption")
        )
    if revised and document.measurements:
        observations = [
            f"{metric.title} {metric.value}"
            for metric in document.measurements
            if metric.title in ("Local detail", "JPEG Q90 change", "8-pixel grid")
        ]
        if observations:
            story += [
                p("Additional measurements", "label"),
                p(" · ".join(observations), "caption"),
                p("Full measurements and units are in the web report and report.json.", "caption"),
            ]
    elif document.measurements:
        rows = [[p("Measurement", "label"), p("Observed value", "label")]]
        for metric in document.measurements:
            rows.append([p(metric.title, "label"), p(metric.value + " / " + metric.units, "caption")])
        table = Table(rows, colWidths=[164, WIDTH - 164], hAlign="LEFT", repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(THEME["line"])),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                ]
            )
        )
        story += [
            table,
            Spacer(1, 8),
            p(
                "Camera photographs and generated images can share these values. Scene texture, lighting, editing and compression change them; they do not establish origin.",
                "caption",
            ),
        ]
    story += [p("Limits" if revised else "Limits and next step", "label")]
    story += [p(line, "caption") for line in document.limitations]
    if document.notes:
        story += [p("Reviewer notes / unverified", "label")]
        supported = pdfmetrics.getFont("ReportSans").face.charToGlyph
        for note in document.notes[:2]:
            if any(ord(c) not in supported for c in note if c.isprintable()):
                excerpt = "This note uses a script unsupported by the PDF font. Read the complete note in the interactive viewer or report JSON."
            else:
                excerpt = note[:360] + ("... [excerpt]" if len(note) > 360 else "")
            story.append(p(excerpt, "caption"))
        if len(document.notes) > 2 or any(len(n) > 360 for n in document.notes):
            story.append(
                p("Note excerpts shown. Complete notes remain in report.json and the viewer.", "caption")
            )
    source_block = [Spacer(1, 8), p("Sources used in this report", "label")]
    short = {
        "R1": "C2PA signed provenance",
        "R2": "Community Forensics",
        "R3": "Universal fake image detectors",
        "R4": "ExifTool metadata documentation",
        "R5": "Pillow image encoding",
        "R6": "Official detector and processor",
        "R7": "IPTC Digital Source Type",
        "R8": "Fake or JPEG? Dataset biases",
        "R10": "Camera fingerprint method",
        "R13": "SHA-256 secure hash standard",
        "R14": "Haar wavelet transform reference",
    }
    styles["source"] = ParagraphStyle("source", parent=styles["caption"], spaceAfter=4)
    references = document.references
    if revised:
        prominent = {r for item in [*document.evidence, *exhibits] for r in item.reference_ids}
        references = [ref for ref in references if ref.reference_id in prominent]
    if revised:
        sources = [
            p(f"[{ref.reference_id}] {short.get(ref.reference_id, ref.title)}", "source")
            for ref in references
        ]
        if len(sources) % 2:
            sources.append("")
        if sources:
            index = Table(list(zip(sources[::2], sources[1::2], strict=True)), colWidths=[WIDTH / 2] * 2)
            index.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 0),
                        ("TOPPADDING", (0, 0), (-1, -1), 0),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                    ]
                )
            )
            source_block.append(index)
    else:
        for reference in references:
            source_block.append(
                p(
                    f"[{reference.reference_id}] {short.get(reference.reference_id, reference.title)} / {reference.year}. {urlsplit(reference.url).netloc}",
                    "source",
                )
            )
    source_block.append(
        p(
            "Full citations, findings, recipes and reviewer notes accompany this PDF in report.json.",
            "caption",
        )
    )
    story.append(KeepTogether(source_block))
    output = io.BytesIO()

    def header(canvas, doc):
        canvas.setTitle("OriginScope / " + document.title)
        canvas.setAuthor("OriginScope")
        if fieldbook:
            canvas.setFillColor(colors.HexColor(palette["masthead"]))
            canvas.rect(0, 781, 596, 62, stroke=0, fill=1)
        canvas.setFont("ReportBold", 10)
        canvas.setFillColor(colors.HexColor(palette["mark"] if fieldbook else palette["accent"]))
        canvas.setStrokeColor(colors.HexColor(palette["mark"] if fieldbook else palette["accent"]))
        canvas.setLineWidth(1.1)
        canvas.arc(45, 806, 59, 820, startAng=40, extent=320)
        canvas.setLineWidth(0.6)
        canvas.arc(48, 809, 56, 817, startAng=40, extent=320)
        canvas.circle(57, 818, 0.8, fill=1, stroke=0)
        canvas.drawString(65, 810, "ORIGINSCOPE")
        canvas.setFont("ReportSans", 9)
        canvas.setFillColor(colors.HexColor(palette["muted"]))
        if fieldbook:
            canvas.setFillColor(colors.HexColor(palette["paper"]))
        checked = datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("%d %b %Y / %H:%M UTC")
        canvas.drawRightString(550, 810, checked)
        canvas.drawString(
            45,
            791,
            f"Revision {snapshot['version']} / {snapshot['report_id'][:8]} / file {snapshot['analysis']['original_sha256'][:12]}",
        )
        if revised:
            canvas.setFont("ReportBold", 10)
            canvas.setFillColor(colors.HexColor(palette["muted"]))
            canvas.drawString(45, 768 if fieldbook else 772, ASSESSMENT_NOTICE)

    SimpleDocTemplate(
        output,
        pagesize=(595.28, 841.89),
        leftMargin=45,
        rightMargin=46.28,
        topMargin=88 if revised else 69,
        bottomMargin=48,
    ).build(story, onFirstPage=header, onLaterPages=header, canvasmaker=NumberedCanvas)
    return output.getvalue()
