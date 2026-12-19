"""Visual consumer report. Facts first; method provenance is kept at the back."""

import io
from datetime import UTC, datetime
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
from PIL import ImageChops, ImageEnhance, ImageOps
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
from services.api.app.report_validation import validate_links
from services.api.app.verdict import legacy_verdict as build_verdict

from .reader import PALETTE, flags, picture
from .visuals import Bars, DetailGrid, raster


def render_pdf(snapshot, snapshot_sha):
    policy = snapshot.get("reader_policy")
    if policy in ("investigation-reader-v5", "investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9", "investigation-reader-v10"):
        from .brief import render_pdf as render_brief

        return render_brief(snapshot, snapshot_sha)
    if policy in ("investigation-reader-v1", "investigation-reader-v2", "investigation-reader-v3", "investigation-reader-v4"):
        from .editorial import render_pdf as render_editorial
        return render_editorial(snapshot, snapshot_sha)
    if policy == "compact-reader-v1":
        from .compact import render_pdf as render_compact

        return render_compact(snapshot, snapshot_sha)
    if policy not in (None, "visual-reader-v1", "visual-reader-v2"):
        raise ValueError("REPORT_READER_POLICY_UNSUPPORTED")
    return render_legacy(snapshot, snapshot_sha)


def render_legacy(snapshot, snapshot_sha):
    font = Path(reportlab.__file__).parent / "fonts/Vera.ttf"
    pdfmetrics.registerFont(TTFont("OriginScopeVera", str(font)))
    pdfmetrics.registerFont(TTFont("OriginScopeVeraBold", str(font.with_name("VeraBd.ttf"))))
    styles = {
        "body": ParagraphStyle(
            "body",
            fontName="OriginScopeVera",
            fontSize=9,
            leading=13.5,
            spaceAfter=7,
            textColor=colors.HexColor("#31465B"),
        ),
        "small": ParagraphStyle(
            "small",
            fontName="OriginScopeVera",
            fontSize=7.3,
            leading=10.5,
            spaceAfter=5,
            textColor=colors.HexColor("#52677A"),
        ),
        "h1": ParagraphStyle(
            "h1",
            fontName="OriginScopeVeraBold",
            fontSize=25,
            leading=30,
            spaceAfter=13,
            textColor=colors.HexColor("#133449"),
        ),
        "h2": ParagraphStyle(
            "h2",
            fontName="OriginScopeVeraBold",
            fontSize=12,
            leading=17,
            spaceBefore=8,
            spaceAfter=6,
            keepWithNext=True,
            textColor=colors.HexColor("#133449"),
        ),
        "eyebrow": ParagraphStyle(
            "eyebrow",
            fontName="OriginScopeVeraBold",
            fontSize=8,
            leading=12,
            spaceAfter=9,
            textColor=colors.HexColor("#297E9D"),
        ),
    }

    def p(text, style="body"):
        return Paragraph(escape("".join(c if c.isprintable() else " " for c in str(text))), styles[style])

    story = []

    def add(text, style="body"):
        story.append(p(text, style))

    def table(rows, widths=None):
        result = Table(
            [
                [c if isinstance(c, list) or hasattr(c, "wrap") else p(c, "small") for c in row]
                for row in rows
            ],
            colWidths=widths or [155, 350],
            repeatRows=1,
            hAlign="LEFT",
        )
        result.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8F0F5")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#D9E3EA")),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        for row_index, row in enumerate(rows[1:], 1):
            for column, cell in enumerate(row):
                if isinstance(cell, str):
                    code = cell.split(" ", 1)[0]
                    if code in PALETTE:
                        result.setStyle(
                            TableStyle(
                                [
                                    (
                                        "BACKGROUND",
                                        (column, row_index),
                                        (column, row_index),
                                        colors.HexColor(PALETTE[code][1]),
                                    )
                                ]
                            )
                        )
        story.extend([result, Spacer(1, 9)])

    def card(color, title, lines):
        ink, background = PALETTE[color]
        content = [p(title, "h2"), *[p(line) for line in lines]]
        box = Table([[content]], colWidths=[505], hAlign="LEFT")
        box.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(background)),
                    ("LINEBEFORE", (0, 0), (0, -1), 4, colors.HexColor(ink)),
                    ("LEFTPADDING", (0, 0), (-1, -1), 13),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.extend([KeepTogether([box]), Spacer(1, 10)])

    analysis = snapshot["analysis"]
    review = snapshot.get("review") or build_review(analysis["findings"], analysis["stages"])
    validate_links(analysis, review, require_references=snapshot.get("schema_version") == "report-v4")
    values = {f["claim_type"]: f["value"] for f in analysis["findings"]}
    technical = next(
        (f["value"] for f in analysis["findings"] if f["method_id"] == "bounded-raster-diagnostics"), {}
    )
    stats = technical.get("sample_statistics", {})
    spatial = technical.get("spatial_diagnostics")
    technical_label = next(
        (
            f"F{i}"
            for i, f in enumerate(analysis["findings"], 1)
            if f["method_id"] == "bounded-raster-diagnostics"
        ),
        "Unavailable",
    )
    image = picture(snapshot)
    alerts = flags(analysis, review)
    red = [f for f in alerts if f["color"] == "RED"]
    decision = (
        analysis["assessment"].get("verdict")
        or build_verdict(analysis["findings"], analysis.get("status", "PARTIAL")).model_dump()
    )
    title = decision["title"]

    add("ORIGINSCOPE  /  YOUR IMAGE REPORT", "eyebrow")
    add("What does this image tell us?", "h1")
    add(datetime.fromtimestamp(snapshot["created_at"], UTC).strftime("Checked %d %B %Y, %H:%M UTC"), "small")
    if image:
        display = raster(image, 205, 160)
        summary = [
            p(title, "h2"),
            p("Read the flags below before deciding whether to trust or share this image."),
            p(
                "The picture shown is a sanitized display preview. The tests use the preserved original.",
                "small",
            ),
        ]
        table([[display, summary]], [225, 280])
    card(
        decision["color"],
        "VERDICT: " + title,
        [
            decision["explanation"],
            "Supporting evidence: "
            + (
                ", ".join(
                    f"F{index}"
                    for index, finding in enumerate(analysis["findings"], 1)
                    if finding["finding_id"] in decision["finding_ids"]
                )
                or "No completed finding establishes an origin decision."
            )
            + " | Sources: "
            + ", ".join(decision["reference_ids"]),
        ],
    )
    add("Your result at a glance", "h2")
    summary_rows = [["Check", "Result", "What it means for you"]]
    model = values.get("MODEL_ORIGIN_SIGNAL")
    prov = values.get("PROVENANCE_PRESENCE", {})
    summary_rows.append(
        [
            "AI detector",
            f"Score {model['sigmoid_score']:.3g} / 1" if model else "Not available",
            "Experimental clue; not a probability or a confirmed AI finding.",
        ]
    )
    summary_rows.append(
        [
            "Declaration trust",
            "Trusted under local policy"
            if prov.get("trust") == "TRUSTED_UNDER_POLICY"
            else "Signer NOT trusted"
            if prov.get("trust") == "UNTRUSTED"
            else "No trust established",
            "A valid signature connects a statement to this file; it does not make the statement true. [R1]",
        ]
    )
    summary_rows.append(
        [
            "AI declarations",
            "Signed declaration found"
            if red
            else "Editable declaration found"
            if alerts
            else "None established",
            "Read the declaration and signer status. No declaration does not mean a camera photo.",
        ]
    )
    summary_rows.append(
        [
            "Original file",
            "Integrity checked" if "BYTE_INTEGRITY" in values else "Not checked",
            "Confirms stored bytes; does not tell us who created the picture.",
        ]
    )
    table(summary_rows, [105, 130, 270])
    add("How the colors work", "h2")
    add(
        "RED — a valid signed record declares AI use; check signer trust. AMBER — review needed or an experimental clue. GREEN — only the named check passed. BLUE — descriptive context. GRAY — unavailable. No color certifies a real photograph.",
        "small",
    )
    add("This is an evidence review, not a certificate of image authenticity.", "small")

    story.append(PageBreak())
    add("01 / THE FINDINGS", "eyebrow")
    add("What was found — and why it matters", "h1")
    if alerts:
        for alert in alerts:
            card(
                alert["color"],
                alert["label"],
                [
                    alert["detail"],
                    "This describes declared AI use; it does not prove that every part of the image was generated. Sources: [R1], [R4], [R7].",
                ],
            )
    else:
        card(
            "AMBER",
            "No confirmed AI-origin finding",
            [
                "The available tests do not establish camera capture or AI generation. Missing evidence should not be treated as a clean bill of health."
            ],
        )
    if model:
        add("AI detector response", "h2")
        story.append(Bars([("This image", model["sigmoid_score"])]))
        add(
            "Read this scale: 0 is a lower synthetic-like response; 1 is a higher response from this detector. A score of 0.8 does not mean an 80% chance of AI. No validated pass/fail threshold is available for this deployment. [R2, R3, R6]"
        )
        add(
            "Alternative viewpoint: unfamiliar camera images, editing and compression may affect a detector. A low response can also miss an AI image."
        )
    else:
        card(
            "GRAY",
            "AI detector: no result available",
            [
                "The model check did not produce a completed finding. No AI score or pass/fail result has been substituted."
            ],
        )
    add("Image history and file checks", "h2")
    add(
        "Alternative viewpoint: a genuine camera photo may lose its tags when shared; copied tags can also appear in an AI image. Missing tags do not determine origin. [R4]"
    )
    metadata = values.get("METADATA_DECLARED", {}).get("fields", {})
    table(
        [
            ["Test", "This image", "Plain-language interpretation"],
            [
                "Signed Content Credentials",
                (
                    "No record found"
                    if prov.get("presence") == "ABSENT"
                    else "Record found"
                    if prov.get("presence") == "PRESENT"
                    else "Not assessed"
                )
                + "; "
                + (
                    "signature matches file"
                    if prov.get("validation") == "VALID"
                    else "record validation failed"
                    if prov.get("validation") == "INVALID"
                    else "no valid signature result"
                )
                + "; "
                + (
                    "signer trusted under this policy"
                    if prov.get("trust") == "TRUSTED_UNDER_POLICY"
                    else "signer not trusted under this policy"
                    if prov.get("trust") == "UNTRUSTED"
                    else "signer not assessed"
                ),
                "A valid record binds a declaration to the file. Signer trust is a separate question. [R1]",
            ],
            [
                "Camera / software information",
                f"{len(metadata)} selected fields returned"
                if "METADATA_DECLARED" in values
                else "Not assessed",
                "Editable tags can be removed or copied. They are clues, not proof of origin. [R4]",
            ],
            [
                "File integrity",
                "GREEN — stored bytes match" if "BYTE_INTEGRITY" in values else "GRAY — no finding",
                "A hash checks file handling after upload. AI images can pass this check too.",
            ],
        ],
        [120, 170, 215],
    )
    if metadata:
        table(
            [["Selected declaration", "Recorded text"], *[[k, str(v)] for k, v in list(metadata.items())[:6]]]
        )

    story.append(PageBreak())
    add("02 / CONTRAST & DETAIL", "eyebrow")
    add("The image's contrast and detail", "h1")
    add("These measurements describe brightness and texture. They are not standalone AI tests.")
    measurements = [
        ("Brightness", "luminance_mean_0_255", 255, "Average light level: 0 is black and 255 is white."),
        (
            "Contrast",
            "luminance_stddev",
            127.5,
            "Spread of light and dark values. This is not a sensor-noise measurement.",
        ),
        (
            "Tonal variety",
            "luminance_entropy_bits",
            8,
            "Variety of gray levels, measured in bits; it is not a measure of creativity or realism.",
        ),
    ]
    for label, key, maximum, explanation in measurements:
        add(label, "h2")
        if stats.get(key) is not None:
            story.append(Bars([("This image", stats[key])], maximum=maximum))
        else:
            add("No completed measurement available.")
        add(explanation)
    add("Your image compared with camera and AI images", "h2")
    table(
        [
            ["Property", "This image", "Camera photos", "AI images"],
            [
                "Contrast",
                f"{stats['luminance_stddev']:.3g}"
                if stats.get("luminance_stddev") is not None
                else "Unavailable",
                "Depends on scene, exposure and editing.",
                "Depends on the generated scene and later editing.",
            ],
            [
                "Texture / tonal variety",
                f"{stats['luminance_entropy_bits']:.3g} bits"
                if stats.get("luminance_entropy_bits") is not None
                else "Unavailable",
                "Can be smooth or detailed.",
                "Can be smooth or detailed.",
            ],
            [
                "Validated origin reference band",
                "Not available",
                "No source-matched reference set admitted.",
                "No source-matched reference set admitted.",
            ],
        ],
        [115, 80, 155, 155],
    )
    card(
        "BLUE",
        "What this means",
        [
            "A flat background can have low contrast whether it was photographed, drawn or generated. A detailed scene can have high tonal variety in either group. This report cannot assign a red AI flag from those measurements alone. [R2, R5]",
            "Hypothetical example: photographing a plain wall produces little brightness variation. That is not evidence of AI.",
        ],
    )
    add(
        "Measurement note: statistics use an encoded-raster sample with a longest edge of at most 256 pixels. Chart ends are mathematical scale limits, not camera/AI reference ranges. [R5]",
        "small",
    )

    story.append(PageBreak())
    add("03 / COMPRESSION & RESIZING", "eyebrow")
    add("What changes when the image is compressed?", "h1")
    if image:
        crop = ImageOps.fit(image, (240, 180), method=reportlab_resampling(), centering=(0.5, 0.5))
        encoded = io.BytesIO()
        crop.save(encoded, format="JPEG", quality=35, subsampling=2)
        from PIL import Image

        with Image.open(io.BytesIO(encoded.getvalue())) as decoded:
            compressed = decoded.convert("RGB")
        difference = ImageEnhance.Brightness(ImageChops.difference(crop, compressed)).enhance(8)
        table(
            [
                ["Preview center area", "Extra JPEG compression", "Changed pixels ×8"],
                [raster(crop, 155, 120), raster(compressed, 155, 120), raster(difference, 155, 120)],
            ],
            [168, 168, 169],
        )
        add(
            "Visual example using the sanitized display preview: a center crop fitted to 240 × 180 pixels, then JPEG quality 35 with 4:2:0 chroma sampling. The difference view is brightened eight times to make changes visible. It is not a tampering map or the source of the model measurements below. [R5]",
            "small",
        )
    else:
        add("No frozen display preview exists in this older report. No substitute image is shown.")
    table(
        [
            ["Camera photos after compression", "AI images after compression"],
            [
                "JPEG encoding can change fine detail and color. The effect depends on content and encoding settings.",
                "JPEG encoding can also change fine detail and color. Similar effects do not reveal how the picture was created.",
            ],
        ],
        [252, 253],
    )
    sensitivity = values.get("PROCESSING_SENSITIVITY")
    add("How this image's detector response changed", "h2")
    if sensitivity:
        names = {
            "original": "Original file",
            "jpeg_q90": "JPEG quality 90",
            "jpeg_q70": "JPEG quality 70",
            "resize75_jpeg90": "75% size + JPEG 90",
        }
        story.append(
            Bars(
                [
                    (names.get(r["transform_id"], r["transform_id"]), r["sigmoid_score"])
                    for r in sensitivity["rows"]
                ]
            )
        )
        add(
            "These are actual detector reruns on copies made from the original. JPEG reruns use "
            + ", ".join(sorted({r["parameters"]["subsampling"] for r in sensitivity["rows"][1:]}))
            + " color sampling; the resized copy uses Lanczos resizing. Longer bars mean a higher synthetic-like response, not a greater verified chance of AI. [R2, R5, R6]"
        )
        scores = [r["sigmoid_score"] for r in sensitivity["rows"]]
        add(
            f"Observed response range: {min(scores):.4g} to {max(scores):.4g} across one original and three derived copies. Compression changes color/detail information; a response change does not identify the original source. [R2, R5, R6]",
            "small",
        )
        add(
            "What to take away: this shows sensitivity to processing. A changing score is not proof of AI, and a stable score is not proof of camera capture. All views come from one image."
        )
    else:
        card(
            "GRAY",
            "Processing test was not completed",
            [
                "No before/after detector results are available. Select Deep inspection to request bounded JPEG and resizing reruns."
            ],
        )

    story.append(PageBreak())
    if spatial:
        add("04 / PIXEL & PROCESSING TRACES", "eyebrow")
        add("What do the pixel traces show?", "h1")
        region = spatial["region"]
        add(
            f"Measured from {technical_label}: an unchanged {region['width']} × {region['height']} pixel center region, starting at encoded pixel ({region['x']}, {region['y']}). No resizing was applied. These tests describe processing and detail; they do not classify origin. [R5, R8, R10]"
        )
        if spatial["status"] == "COMPLETED":
            add("Local detail across sixteen areas", "h2")
            table(
                [
                    [
                        DetailGrid(spatial["cells"]),
                        [
                            p(
                                "Each cell measures how strongly a pixel differs from its four neighbors (root mean square). Darker blue means more local detail within this region, not suspicious or AI-generated pixels."
                            ),
                            p(
                                "Edges, hair, fabric, sharpening, noise and compression all contribute. This is not a camera sensor fingerprint or a tampering map. [R10]",
                                "small",
                            ),
                        ],
                    ]
                ],
                [235, 270],
            )
            block = spatial["block_grid"]

            def number(value):
                return f"{value:.3g}" if value is not None else "Undefined: zero baseline"

            table(
                [
                    ["Measurement", "This region", "What it tells you"],
                    [
                        "Local-detail RMS",
                        number(spatial["residual_rms"]) + " levels",
                        "Strength of local differences. Smooth and detailed regions occur in both origins.",
                    ],
                    [
                        "8-pixel grid ratio, horizontal / vertical",
                        number(block["horizontal"]["ratio"]) + " / " + number(block["vertical"]["ratio"]),
                        "Difference across an 8-pixel grid divided by differences elsewhere. Ratios are descriptive, not evidence of AI or a compression count.",
                    ],
                    [
                        "Extra JPEG Q90 error",
                        number(spatial["recompression"]["luminance_mae"]) + " levels MAE",
                        "Average gray-level change caused by one deliberate re-encode. This is not error-level tampering detection.",
                    ],
                ],
                [140, 100, 265],
            )
            add("Alternative viewpoint", "h2")
            add(
                "A photographed brick wall can produce repeating grid edges. A camera's denoising can reduce local detail; a generated scene can contain abundant detail. Similar traces can arise through different histories. [R8, R10]"
            )
            add(
                "Hypothetical example: exporting a genuine photo twice through an editor changes its compression error without changing where the scene came from.",
                "small",
            )
        else:
            card(
                "GRAY",
                "Pixel-context measurements unavailable",
                [
                    "This image is too small: the recipe needs at least 16 pixels in both dimensions. No zero measurement or clean result has been substituted."
                ],
            )
        add(
            "Region only: this cannot inspect other parts of the picture. The grid uses encoded orientation, which can differ from the rotated display preview. Exact sample counts, units, quantization tables and recipes are retained in report.json.",
            "small",
        )
        story.append(PageBreak())

    add("05 / YOUR NEXT STEP" if spatial else "04 / YOUR NEXT STEP", "eyebrow")
    add("What should you do with this result?", "h1")
    card(
        "AMBER",
        "Treat origin as unresolved unless corroborated",
        [
            "Ask for the original file or a documented earlier copy. Check who supplied it and whether their account is supported by a trustworthy signed history.",
            "If the image could affect an important decision, obtain independent review. Do not use contrast, missing metadata or one detector score as the deciding fact.",
        ],
    )
    add("What this check cannot tell you", "h2")
    add(
        "This run does not independently prove that the depicted event happened. It does not identify every edited pixel, attribute a physical camera, or verify all watermark systems."
    )
    table(
        [
            ["Requested check", "Outcome"],
            *[
                [
                    {
                        "integrity": "Original-file fingerprint",
                        "container": "File type and dimensions",
                        "metadata": "Camera and software tags",
                        "c2pa": "Signed image history",
                        "technical": "Image structure, detail and processing context",
                        "cf224": "AI detector",
                        "stability": "Detector response after processing",
                    }.get(s["name"], s["name"].replace("_", " ")),
                    "Completed"
                    if s["status"] == "COMPLETED"
                    else f"Not completed: {s.get('reason_code') or s['status']}",
                ]
                for s in analysis["stages"]
            ],
        ]
    )
    add(
        f"{review['completed_methods']} of {review['requested_methods']} requested methods completed. This is a work count, not an authenticity confidence score.",
        "small",
    )
    if snapshot.get("reviewer_note"):
        add("Human reviewer note (unverified statement)", "h2")
        add(snapshot["reviewer_note"])
    if context := snapshot.get("case_context"):
        add("Notes supplied with this case", "h2")
        add(context["title"])
        for note in context["notes"]:
            add(f"Human note, revision {note['revision']} — unverified", "h2")
            add(note["text"])
    add(snapshot["privacy"], "small")

    story.append(PageBreak())
    add("06 / SOURCES & RECEIPT" if spatial else "05 / SOURCES & RECEIPT", "eyebrow")
    add("Where the explanations come from", "h1")
    add("References and method scope", "h2")
    add(
        "References explain the tests. Their published results are not this image's accuracy or a validated normal range.",
        "small",
    )
    for ref in sorted(review["references"], key=lambda r: r["reference_id"]):
        add(f"[{ref['reference_id']}] {ref['title']} — {ref['publisher']}, {ref['year']}", "small")
        add(ref["url"], "small")
    add("Technical appendix / file receipt", "h2")
    add(f"Report {snapshot['report_id']} / revision {snapshot['version']}", "small")
    for name, digest in (
        ("Original SHA-256", analysis["original_sha256"]),
        ("Configuration SHA-256", analysis["config_sha256"]),
        ("Report snapshot SHA-256", snapshot_sha),
    ):
        add(name + ": " + digest, "small")
    add(
        "SHA-256 is a file fingerprint. The detached receipt verifies PDF/JSON bytes; it does not certify image origin. Exact findings, methods, recipes and configuration are retained in report.json.",
        "small",
    )
    for index, f in enumerate(analysis["findings"], 1):
        add(f"F{index}: {f['method_id']} {f['method_version']} / finding {f['finding_id']}", "small")

    def footer(canvas, doc):
        if doc.page > 100:
            raise ValueError("REPORT_PAGE_LIMIT")
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#D9E3EA"))
        canvas.line(45, 37, 550, 37)
        canvas.setFont("OriginScopeVera", 7)
        canvas.setFillColor(colors.HexColor("#52677A"))
        canvas.drawString(45, 24, "OriginScope  /  Private image report  /  Read flags in their stated scope")
        canvas.drawRightString(550, 24, str(doc.page))
        canvas.restoreState()

    output = io.BytesIO()
    SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=45,
        rightMargin=45,
        topMargin=40,
        bottomMargin=50,
        title="OriginScope — Your image report",
        author="OriginScope",
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    return output.getvalue()


def reportlab_resampling():
    from PIL import Image

    return Image.Resampling.LANCZOS
