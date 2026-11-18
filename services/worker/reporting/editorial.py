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


class Exhibit(Flowable):
    def __init__(self, item):
        super().__init__()
        self.item, self.width = item, WIDTH
        self.height = 174 if item.kind == "processing" else 140 if item.kind == "detail" else 146

    def draw(self):
        c, item = self.canv, self.item
        c.setFont("ReportSans", 10)
        c.setFillColor(colors.HexColor(THEME["ink"]))
        if item.kind == "processing":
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
            scale = min(310 / g.width, 105 / g.height)
            w, h = g.width * scale, g.height * scale
            x, y = (310 - w) / 2, 22 + (105 - h) / 2
            c.setFillColor(colors.HexColor(THEME["surface"]))
            c.setStrokeColor(colors.HexColor(THEME["muted"]))
            c.rect(x, y, w, h, fill=1, stroke=1)
            c.setStrokeColor(colors.HexColor(THEME["accent"]))
            c.setLineWidth(2)
            c.rect(
                x + g.x * scale,
                y + h - (g.y + g.crop_height) * scale,
                g.crop_width * scale,
                g.crop_height * scale,
                fill=0,
                stroke=1,
            )
            c.setFillColor(colors.HexColor(THEME["ink"]))
            c.setFont("ReportSerif", 27)
            c.drawString(340, 72, f"{g.fraction:.0%}")
            c.setFont("ReportSans", 10)
            c.drawString(340, 53, "geometric frame area")
            c.drawString(340, 34, f"{g.width:g} x {g.height:g} px")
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

    def __init__(self, image):
        super().__init__()
        self.width, self.height = WIDTH, 224
        self.spaceAfter = 6
        self.image = image.copy()
        self.image.thumbnail((1008, 448))

    def draw(self):
        self.canv.setFillColor(colors.HexColor(THEME["surface"]))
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
    image = picture(snapshot)
    if image is None:
        raise ValueError("REPORT_IMAGE_REQUIRED")
    fonts = ROOT / "apps/web/public/report-fonts"
    for name, file in [
        ("ReportSans", "SourceSans3-Regular.ttf"),
        ("ReportBold", "SourceSans3-Semibold.ttf"),
        ("ReportSerif", "SourceSerif4-Semibold.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    styles = {
        "body": ParagraphStyle(
            "body",
            fontName="ReportSans",
            fontSize=11.5,
            leading=15.5,
            textColor=colors.HexColor(THEME["ink"]),
            spaceAfter=6,
        ),
        "caption": ParagraphStyle(
            "caption",
            fontName="ReportSans",
            fontSize=9.5,
            leading=12.5,
            textColor=colors.HexColor(THEME["muted"]),
            spaceAfter=7,
        ),
        "heading": ParagraphStyle(
            "heading",
            fontName="ReportSerif",
            fontSize=18,
            leading=23,
            textColor=colors.HexColor(THEME["ink"]),
            spaceAfter=12,
        ),
        "result": ParagraphStyle(
            "result",
            fontName="ReportSerif",
            fontSize=28,
            leading=32,
            textColor=colors.HexColor(THEME.get(document.tone, THEME["ink"])),
            spaceAfter=9,
        ),
        "label": ParagraphStyle(
            "label",
            fontName="ReportBold",
            fontSize=11,
            leading=14,
            textColor=colors.HexColor(THEME["ink"]),
            spaceAfter=5,
        ),
    }

    def p(text, style="body"):
        return Paragraph(escape(str(text)), styles[style])

    def refs(item):
        return "Sources " + ", ".join(item.reference_ids)

    def heading(title):
        return [p(title, "heading")]

    story = [
        p("IMAGE EVIDENCE REPORT", "label"),
        p(document.title, "result"),
        p(document.explanation),
        p(document.trust, "caption"),
        Spacer(1, 8),
        Preview(image),
        p("Sanitized display preview. Original bytes preserved.", "caption"),
        Spacer(1, 10),
        p("What supports this result", "heading"),
    ]
    for i, row in enumerate(document.evidence[:3], 1):
        table = Table(
            [
                [
                    p(f"0{i}", "heading"),
                    [
                        p(row.title + " / " + row.status, "label"),
                        p(row.interpretation),
                        p(refs(row), "caption"),
                    ],
                ]
            ],
            colWidths=[36, WIDTH - 36],
        )
        table.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEABOVE", (0, 0), (-1, -1), 0.5, colors.HexColor(THEME["line"])),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(KeepTogether([table]))
    story += [Spacer(1, 8), p("Next action", "label"), p(document.next_step)]
    deep = any(e.kind == "processing" for e in document.exhibits)
    story += [PageBreak()] + heading(
        "What the checks show" if deep else "Evidence and supporting observations"
    )
    exhibits = [e for e in document.exhibits if e.kind in ("processing", "coverage")]
    for i, exhibit in enumerate(exhibits, 1):
        story += [
            KeepTogether(
                [
                    p(f"EXHIBIT {i:02d} / " + exhibit.title, "label"),
                    Exhibit(exhibit),
                    p(exhibit.caption + " " + refs(exhibit), "caption"),
                    Spacer(1, 12),
                ]
            )
        ]
    if deep:
        if len(exhibits) > 1:
            story += [PageBreak()] + heading("Supporting observations")
        for exhibit in document.exhibits:
            if exhibit.kind == "detail":
                story += [
                    KeepTogether(
                        [
                            p(exhibit.title, "label"),
                            Exhibit(exhibit),
                            p(exhibit.caption + " " + refs(exhibit), "caption"),
                        ]
                    )
                ]
    elif not document.deep_requested:
        story.append(p("Deep processing check not requested.", "caption"))
    else:
        story.append(
            p("Deep processing check did not complete; no response chart was substituted.", "caption")
        )
    if document.measurements:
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
    story += [p("Limits and next step", "label")]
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
    for reference in document.references:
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
        canvas.setFont("ReportBold", 10)
        canvas.setFillColor(colors.HexColor(THEME["accent"]))
        canvas.setStrokeColor(colors.HexColor(THEME["accent"]))
        canvas.setLineWidth(1.1)
        canvas.arc(45, 806, 59, 820, startAng=40, extent=320)
        canvas.setLineWidth(0.6)
        canvas.arc(48, 809, 56, 817, startAng=40, extent=320)
        canvas.circle(57, 818, 0.8, fill=1, stroke=0)
        canvas.drawString(65, 810, "ORIGINSCOPE")
        canvas.setFont("ReportSans", 9)
        canvas.setFillColor(colors.HexColor(THEME["muted"]))
        checked = datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("%d %b %Y / %H:%M UTC")
        canvas.drawRightString(550, 810, checked)
        canvas.drawString(
            45,
            791,
            f"Revision {snapshot['version']} / {snapshot['report_id'][:8]} / file {snapshot['analysis']['original_sha256'][:12]}",
        )

    SimpleDocTemplate(
        output, pagesize=(595.28, 841.89), leftMargin=45, rightMargin=46.28, topMargin=69, bottomMargin=48
    ).build(story, onFirstPage=header, onLaterPages=header, canvasmaker=NumberedCanvas)
    return output.getvalue()
