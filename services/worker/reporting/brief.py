"""Accessible print layout for the versioned image-origin brief."""

import io
import json
from datetime import UTC, datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak,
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

from .editorial import ASSESSMENT_NOTICE, ROOT, WIDTH, Exhibit, NumberedCanvas
from .reader import picture

# Token versions are frozen per reader policy so published reports keep their appearance.
THEMES = {
    "investigation-reader-v5": json.loads((ROOT / "packages/report-theme/tokens-v4.json").read_bytes()),
    "investigation-reader-v6": json.loads((ROOT / "packages/report-theme/tokens-v5.json").read_bytes()),
    "investigation-reader-v7": json.loads((ROOT / "packages/report-theme/tokens-v5.json").read_bytes()),
    "investigation-reader-v8": json.loads((ROOT / "packages/report-theme/tokens-v5.json").read_bytes()),
    "investigation-reader-v10": json.loads((ROOT / "packages/report-theme/tokens-v6.json").read_bytes()),
    "investigation-reader-v9": json.loads((ROOT / "packages/report-theme/tokens-v5.json").read_bytes()),
}
THEME = THEMES["investigation-reader-v5"]


def ink(key):
    return colors.HexColor(THEME[key])


class ResponsePlot(Flowable):
    """Unit interval with a single point at the recorded response."""

    def __init__(self, score):
        super().__init__()
        self.width, self.height, self.score = 132, 31, score

    def draw(self):
        canvas = self.canv
        canvas.setFont("ReportSans", 8)
        for start, end, color in ((0, .4, "line"), (.4, .6, "mark"), (.6, .85, "muted"), (.85, 1, "ink")):
            canvas.setFillColor(ink(color))
            canvas.rect(5 + 122 * start, 17, 122 * (end - start), 6, stroke=0, fill=1)
        for point, text in ((0, "0"), (.4, "0.40"), (.6, "0.60"), (.85, "0.85"), (1, "1")):
            canvas.drawCentredString(5 + point * 122, 4, text)
        canvas.setStrokeColor(ink("paper"))
        canvas.setFillColor(ink("accent"))
        canvas.rect(3 + 122 * self.score, 13, 4, 14, stroke=1, fill=1)


class SamplingPlot(Flowable):
    def __init__(self, sampling, regions):
        super().__init__()
        self.sampling, self.regions = sampling, regions
        self.width, self.height = WIDTH, 98

    def draw(self):
        canvas, frame = self.canv, self.sampling
        scale = min(153 / frame.width, 88 / frame.height)
        w, h = frame.width * scale, frame.height * scale
        x, y = (153 - w) / 2, (98 - h) / 2
        canvas.setFillColor(ink("surface"))
        canvas.rect(x, y, w, h, stroke=0, fill=1)
        canvas.setFillColor(ink("mark"))
        canvas.setStrokeColor(ink("accent"))
        for box in frame.boxes:
            canvas.rect(x + w * box.x, y + h * (1 - box.y - box.height),
                        w * box.width, h * box.height, stroke=1, fill=1)
        maximum = max(r.detail for r in self.regions) or 1
        canvas.setFont("ReportSans", 10)
        for i, row in enumerate(self.regions):
            baseline = 82 - 18 * i
            canvas.setFillColor(ink("ink"))
            canvas.drawString(170, baseline, row.label)
            canvas.drawRightString(500, baseline, f"{row.detail:.2f}")
            canvas.setFillColor(ink("surface"))
            canvas.rect(240, baseline, 217, 7, stroke=0, fill=1)
            canvas.setFillColor(ink("accent"))
            canvas.rect(240, baseline, 217 * row.detail / maximum, 7, stroke=0, fill=1)


class RecordPath(Flowable):
    """Linked steps from uploaded file to the scope of the declaration."""

    def __init__(self, steps):
        super().__init__()
        self.steps = steps
        self.width, self.height = 132, len(steps) * 28

    def draw(self):
        canvas = self.canv
        canvas.setStrokeColor(ink("muted"))
        canvas.line(5, self.height - 8, 5, 20)
        for index, step in enumerate(self.steps):
            y = self.height - index * 28 - 10
            canvas.setFillColor(ink("accent"))
            canvas.circle(5, y + 2, 3, stroke=0, fill=1)
            canvas.setFillColor(ink("muted"))
            canvas.setFont("ReportSans", 9)
            canvas.drawString(15, y, step.label)
            canvas.setFillColor(ink("ink"))
            canvas.setFont("ReportBold", 10)
            canvas.drawString(15, y - 11, step.value)


class ImagePlate(Flowable):
    def __init__(self, image, boxes):
        super().__init__()
        self.width, self.height = 210, 154
        self.image, self.boxes = image.copy(), boxes
        self.image.thumbnail((3 * self.width, 3 * self.height))

    def draw(self):
        scale = min(self.width / self.image.width, self.height / self.image.height)
        w, h = self.image.width * scale, self.image.height * scale
        x, y = (self.width - w) / 2, (self.height - h) / 2
        c = self.canv
        c.setFillColor(ink("surface"))
        c.rect(0, 0, self.width, self.height, fill=1, stroke=0)
        c.drawImage(ImageReader(self.image), x, y, w, h)
        for label, box in zip(("A", "B"), self.boxes or ()):
            left, bottom = x + w * box.x, y + h * (1 - box.y - box.height)
            for color, thickness in ((colors.white, 3.5), (ink("masthead"), 1.5)):
                c.setStrokeColor(color)
                c.setLineWidth(thickness)
                c.rect(left, bottom, w * box.width, h * box.height)
            label_y = min(self.height - 11, bottom + h * box.height + 1)
            c.setFillColor(ink("masthead"))
            c.rect(left, label_y, 11, 11, fill=1, stroke=0)
            c.setFillColor(colors.white)
            c.setFont("ReportBold", 8)
            c.drawString(left + 3, label_y + 3, label)


def render_pdf(snapshot, snapshot_sha):
    global THEME
    THEME = THEMES.get(snapshot.get("reader_policy"), THEMES["investigation-reader-v5"])
    doc = snapshot_document(snapshot)
    image = picture(snapshot)
    if image is None:
        raise ValueError("REPORT_IMAGE_REQUIRED")
    fonts = ROOT / "apps/web/public/report-fonts"
    for alias, font in (
        ("ReportSans", "SourceSans3-Regular"),
        ("ReportBold", "SourceSans3-Semibold"),
        ("BriefSerif", "SourceSerif4-Semibold"),
    ):
        pdfmetrics.registerFont(TTFont(alias, str(fonts / (font + ".ttf"))))

    def style(name, font, size, leading, color="ink", after=0):
        return ParagraphStyle(
            name, fontName=font, fontSize=size, leading=leading, textColor=ink(color), spaceAfter=after
        )

    body = style("body", "ReportSans", 11, 14.5)
    small = style("small", "ReportSans", 9.5, 12.5, "muted")
    label = style("label", "ReportBold", 10, 13, "accent", 2)
    strong = style("strong", "ReportBold", 13, 16, after=2)
    section = style("section", "BriefSerif", 23, 28, after=10)
    verdict = style("verdict", "BriefSerif", 38, 42, "paper", 6)
    light = style("light", "ReportSans", 12, 16, "paper")
    kicker = style("kicker", "ReportBold", 11, 15, "mark", 3)

    def p(value, fmt=body):
        return Paragraph(escape(str(value)), fmt)

    def table(rows, widths, padding, commands):
        item = Table(rows, colWidths=widths, hAlign="LEFT")
        item.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    *[
                        (key, (0, 0), (-1, -1), padding)
                        for key in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")
                    ],
                    *commands,
                ]
            )
        )
        return item

    other = [r for r in doc.evidence if r.evidence_key not in ("detector", "secondary-detector")]
    detector = next((r for r in doc.evidence if r.evidence_key == "detector"), None)
    secondary_detector = next((r for r in doc.evidence if r.evidence_key == "secondary-detector"), None)
    boxes = next((r.preview_pair for r in other if r.preview_pair), None)
    result = [p("01 / Result" if doc.reading else "Overall verdict", kicker), p(doc.title, verdict), p(doc.explanation, light)]
    if doc.trust != "Signer trust not assessed":
        result.append(p(doc.trust, light))
    plate = [
        ImagePlate(image, boxes),
        Spacer(1, 4),
        p("A and B mark the first possible matching pair." if boxes else "Image examined", small),
    ]
    hero = table(
        [[result, plate]],
        [270, 234],
        12,
        [("BACKGROUND", (0, 0), (0, 0), ink("masthead")), ("BACKGROUND", (1, 0), (1, 0), ink("surface"))],
    )
    next_step = table(
        [[p("Next action", label), p(doc.next_step)]],
        [85, WIDTH - 85],
        9,
        [("BACKGROUND", (0, 0), (-1, -1), ink("surface"))],
    )
    story = [hero, next_step, Spacer(1, 17), p("What we found", section)]

    def finding(r):
        return KeepTogether(
            [
                table(
                    [
                        [
                            p(r.title, label),
                            [
                                p(r.status, strong),
                                p(r.interpretation, body),
                                *(
                                    [p(r.observation, small)]
                                    if r.evidence_key == "jpeg-coefficients"
                                    and r.status == "Possible trace of an earlier JPEG save"
                                    else []
                                ),
                            ],
                        ]
                    ],
                    [129, WIDTH - 129],
                    7,
                    [("LINEABOVE", (0, 0), (-1, 0), 0.65, ink("line")), ("VALIGN", (0, 0), (-1, -1), "TOP")],
                )
            ]
        )

    story.extend(finding(r) for r in other[:3])
    if not other:
        story.append(p("This inspection returned no completed evidence checks."))
    detector_copy = [
        p(
            "AI detector · Soko-786"
            if doc.policy in ("investigation-reader-v8", "investigation-reader-v9")
            else "AI detector · CF-224",
            label,
        ),
        p(detector.status if detector else doc.detector_status, strong),
        p(detector.interpretation if detector else "There is no model score for this image.", small),
        *(
            [
                p(
                    "Soko-786 is the app display name for the unchanged OwensLab commfor-224 classifier; "
                    "no separately trained Soko-786 checkpoint is installed.",
                    small,
                )
            ]
            if doc.policy in ("investigation-reader-v8", "investigation-reader-v9")
            else []
        ),
        *(
            [
                Spacer(1, 8),
                p("Secondary detector · DINOv3-L LoRA", label),
                p(
                    secondary_detector.status
                    if secondary_detector
                    else (doc.secondary_detector_status or "Unavailable for this inspection"),
                    strong,
                ),
                p(
                    secondary_detector.interpretation
                    if secondary_detector
                    else "There is no secondary model score for this image.",
                    small,
                ),
            ]
            if doc.policy == "investigation-reader-v9"
            else []
        ),
    ]
    policy_copy = [
        p("How the verdict is decided", label),
        p(
            doc.decision_policy,
            small,
        ),
    ]
    story.extend(
        [
            Spacer(1, 12),
            table(
                [[detector_copy, policy_copy]],
                [WIDTH * 0.48, WIDTH * 0.52],
                10,
                [
                    ("BACKGROUND", (0, 0), (-1, -1), ink("surface")),
                    ("LINEABOVE", (0, 0), (-1, 0), 1.5, ink("accent")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ],
            ),
            PageBreak(),
        ]
    )
    if doc.reading:
        rows = {row.evidence_key: row for row in doc.evidence}
        story = [hero, next_step, Spacer(1, 8), p(doc.reading.scope)]
        for offset in range(0, len(doc.checks), 4):
            group = doc.checks[offset:offset + 4]
            cells = []
            for check in group:
                done = check.status == "COMPLETED"
                state = {"UNSUPPORTED": "Unavailable", "ERROR": "Could not complete",
                         "NOT_APPLICABLE": "Not applicable", "QUEUED": "Not started",
                         "RUNNING": "In progress"}.get(check.status, check.status.capitalize())
                cells.append(table(
                    [[[p(check.title, small), p(state, label if done else small)]]],
                    [120], 2,
                    [("LINEABOVE", (0, 0), (-1, 0), 2, ink("green" if done else "muted"),
                      0, None if done else [4, 3])],
                ))
            story.extend([Spacer(1, 8), table([cells], [126] * len(cells), 0, [])])
        if doc.reading.sampling:
            regions = next(item for item in doc.exhibits if item.kind == "regions")
            story.append(KeepTogether([
                Spacer(1, 10), p(regions.title, strong), p(regions.caption, small),
                SamplingPlot(doc.reading.sampling, regions.regions),
            ]))
        for direction, heading, empty in (
            ("support", "02 / Evidence in favour", "No completed check directly supports AI generation."),
            ("challenge", "03 / Evidence against", "No completed check directly challenges AI generation."),
        ):
            items = [item for item in doc.reading.observations if item.direction == direction]
            lead = [Spacer(1, 14), p(f"{heading}  ({len(items)})", section)]
            if not items:
                story.append(KeepTogether([*lead, p(empty + " The origin may still be uncertain.")]))
            for index, item in enumerate(items, 1):
                sources = [rows[key] for key in item.evidence_keys]
                exhibit = []
                for i, row in enumerate(sources):
                    exhibit.append(p(row.title, label))
                    if item.responses:
                        score = item.responses[i]
                        exhibit.extend([p(f"Response {score:.4f}", body), ResponsePlot(score),
                                        p("Weak from 0.40, elevated from 0.60, strong from 0.85.", small)])
                    else:
                        exhibit.append(RecordPath(item.steps))
                    exhibit.append(p(", ".join(row.reference_ids), small))
                detail = [p(f"{index:02}   {item.title}", strong), p(item.observation),
                          p(item.meaning), Spacer(1, 4), p(item.limitation, small)]
                story.append(KeepTogether([*(lead if index == 1 else []), table(
                    [[exhibit, detail]], [155, WIDTH - 155], 9,
                    [("BACKGROUND", (0, 0), (0, 0), ink("surface")),
                     ("LINEABOVE", (0, 0), (-1, 0), 0.7, ink("line"))],
                )]))
        story.extend([CondPageBreak(420), p("Technical appendix", section), *policy_copy, Spacer(1, 10)])
    if doc.reading or doc.policy in ("investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9"):
        status_labels = {
            "QUEUED": "Not started",
            "RUNNING": "In progress",
            "COMPLETED": "Completed",
            "UNSUPPORTED": "Unavailable",
            "NOT_APPLICABLE": "Not applicable",
            "ERROR": "Could not complete",
            "CANCELLED": "Cancelled",
        }
        story.extend(
            [
                p("Requested checks", section),
                p(
                    "Each row shows what happened. An unavailable or unfinished check is not evidence "
                    "for or against AI origin.",
                    body,
                ),
            ]
        )
        for check in doc.checks:
            parts = [
                p(check.title, label),
                p(status_labels[check.status], strong),
                p(check.result, body),
            ]
            if check.reference_ids:
                parts.append(p("Sources: " + ", ".join(check.reference_ids), small))
            if check.reason_code:
                parts.append(p("Technical status: " + check.reason_code, small))
            story.append(
                KeepTogether(
                    [
                        table(
                            [[parts]],
                            [WIDTH],
                            8,
                            [
                                ("LINEABOVE", (0, 0), (-1, 0), 0.65, ink("line")),
                                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ],
                        )
                    ]
                )
            )
        story.append(
            p("Exact finding identifiers and method recipes are preserved in the accompanying JSON.", small)
        )
    if not doc.reading:
        story.append(p("Evidence and supporting observations", section))
        story.extend(finding(r) for r in other[3:])
    for item in doc.exhibits:
        if doc.reading and doc.reading.sampling and item.kind == "regions":
            continue
        if item.kind in ("processing", "regions", "coverage"):
            story.extend(
                [
                    Spacer(1, 8),
                    KeepTogether(
                        [p(item.title, strong), p(item.caption, small), Exhibit(item, True, THEME, serif="BriefSerif")]
                    ),
                ]
            )
    if doc.measurements:
        story.append(p("Measurement values", strong))
        story.extend(p(f"{m.title} · {m.value} · {m.units}", small) for m in doc.measurements)
    story.extend([Spacer(1, 8), p("Limits of this inspection", strong), p(doc.trust, small)])
    story.extend(p(line, small) for line in doc.limitations)
    if doc.notes:
        story.extend([Spacer(1, 8), p("Reviewer notes / unverified", strong)])
        glyphs = pdfmetrics.getFont("ReportSans").face.charToGlyph
        for note in doc.notes[:2]:
            text = note[:360] + ("… [excerpt]" if len(note) > 360 else "")
            if any(ord(ch) not in glyphs for ch in note if ch.isprintable()):
                text = "This note uses a script unsupported by the PDF font. Read the complete note in the web report."
            story.append(p(text, small))
        if len(doc.notes) > 2 or any(len(n) > 360 for n in doc.notes):
            story.append(
                p("Note excerpts shown. Complete notes are in the web report and report JSON.", small)
            )
    sources = [p("Sources used in this report", strong)]
    sources.extend(p(f"{r.reference_id} · {r.publisher} · {r.title}", small) for r in doc.references)
    if doc.reading:
        story.append(KeepTogether([Spacer(1, 8), *sources]))
    else:
        story.extend([Spacer(1, 8), *sources])
    output = io.BytesIO()
    date = datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("%d %b %Y · %H:%M UTC")

    def header(c, _doc):
        c.setTitle("OriginScope | Image origin report")
        c.setAuthor("OriginScope")
        c.setFillColor(ink("ink"))
        c.setFont("ReportBold", 15)
        c.drawString(45, 803, "OriginScope")
        c.setFont("ReportSans", 12)
        c.drawString(128, 803, "/   Image origin report")
        c.setFont("ReportSans", 9)
        c.drawRightString(550, 804, date)
        c.setStrokeColor(ink("line"))
        c.line(45, 793, 550, 793)
        c.setFillColor(ink("muted"))
        c.drawString(45, 778, ASSESSMENT_NOTICE)
        c.drawRightString(
            550, 778, f"Rev {snapshot['version']} · File {snapshot['analysis']['original_sha256'][:12]}"
        )

    SimpleDocTemplate(
        output, pagesize=(595.28, 841.89), leftMargin=39, rightMargin=40.28, topMargin=76, bottomMargin=48
    ).build(story, onFirstPage=header, onLaterPages=header, canvasmaker=NumberedCanvas)
    return output.getvalue()
