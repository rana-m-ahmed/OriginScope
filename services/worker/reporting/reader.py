"""Reader-facing report semantics: colors name evidence scope, never an invented AI threshold."""

import base64
import hashlib
import io
import math

from PIL import Image

PALETTE = {
    "RED": ("#A72835", "#FBECEF"),
    "AMBER": ("#946008", "#FFF4DB"),
    "GREEN": ("#176A53", "#EAF6F0"),
    "BLUE": ("#235C8C", "#EAF2FA"),
    "GRAY": ("#566474", "#F0F3F6"),
}


def flags(analysis, review):
    result = []
    for panel in review["panels"]:
        relevance = panel["origin_relevance"]
        if relevance == "SIGNED_GENERATIVE_ASSERTION":
            color, label = "RED", "AI use declared in a valid signed record"
        elif relevance == "EDITABLE_GENERATIVE_DECLARATION":
            color, label = "AMBER", "AI use declared in editable information"
        else:
            continue
        result.append(
            {
                "color": color,
                "label": label,
                "finding_ids": panel["finding_ids"],
                "detail": (
                    "The attached history record says AI was used to create or edit the image. Its signature matches this file. "
                    + (
                        "The signer is trusted under the current policy. "
                        if any(
                            f["claim_type"] == "PROVENANCE_PRESENCE"
                            and f["value"].get("trust") == "TRUSTED_UNDER_POLICY"
                            for f in analysis.get("findings", [])
                        )
                        else "The signer is untrusted under the current policy, so corroboration is needed. "
                    )
                    + "A matching signature verifies the record's connection to the file; it does not verify every statement made by its author."
                    if color == "RED"
                    else "An editable tag says AI was used. Anyone able to edit that tag can change this declaration, so it needs independent corroboration."
                ),
            }
        )
    return result


def picture(snapshot):
    """Only bounded embedded, hashed server-generated JPEG bytes; never URLs or filesystem paths."""
    value = snapshot.get("display_image")
    if not value:
        return None
    if value.get("encoding") != "base64-jpeg" or len(value["data"]) > 1_400_000:
        raise ValueError("INVALID_REPORT_IMAGE")
    raw = base64.b64decode(value["data"], validate=True)
    if hashlib.sha256(raw).hexdigest() != value["sha256"]:
        raise ValueError("REPORT_IMAGE_HASH_MISMATCH")
    with Image.open(io.BytesIO(raw)) as image:
        if image.format != "JPEG" or image.width * image.height > 4_000_000:
            raise ValueError("REPORT_IMAGE_LIMIT")
        image.load()
        return image.convert("RGB")


def measurement_cards(analysis):
    """Display measurements with qualitative comparisons, never invented reference bands."""
    findings = analysis["findings"]
    technical = next((f["value"] for f in findings if f["method_id"] == "bounded-raster-diagnostics"), {})
    stats = technical.get("sample_statistics", {})
    spatial = technical.get("spatial_diagnostics") or {}
    model = next(
        (
            f["value"]
            for f in findings
            if f["claim_type"] == "MODEL_ORIGIN_SIGNAL" and f.get("method_id") != "dinov3l-lora"
        ),
        {},
    )
    secondary_model = next(
        (
            f["value"]
            for f in findings
            if f["claim_type"] == "MODEL_ORIGIN_SIGNAL" and f.get("method_id") == "dinov3l-lora"
        ),
        {},
    )
    sensitivity = next((f["value"] for f in findings if f["claim_type"] == "PROCESSING_SENSITIVITY"), {})

    def number(value):
        return (
            f"{value:.3g}"
            if isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value)
            else "Unavailable"
        )

    def metric(
        title, value, units, camera, ai, references, claim="FILE_STRUCTURAL", method=None, maximum=None
    ):
        labels = [
            f"F{i}"
            for i, f in enumerate(findings, 1)
            if f["claim_type"] == claim and (not method or f["method_id"] == method)
        ]
        return {
            "title": title,
            "value": number(value),
            "raw": value,
            "units": units,
            "camera": camera,
            "ai": ai,
            "references": references,
            "findings": labels,
            "maximum": maximum,
        }

    cards = [
        metric(
            "Brightness",
            stats.get("luminance_mean_0_255"),
            "0 black to 255 white",
            "Scene and exposure set brightness.",
            "Scene and editing set brightness.",
            ["R5"],
            method="bounded-raster-diagnostics",
            maximum=255,
        ),
        metric(
            "Contrast",
            stats.get("luminance_stddev"),
            "gray-level spread",
            "Lighting and editing change contrast.",
            "Generation and editing change contrast.",
            ["R5", "R8"],
            method="bounded-raster-diagnostics",
            maximum=127.5,
        ),
        metric(
            "Tonal variety",
            stats.get("luminance_entropy_bits"),
            "gray-tone variety, 0-8 bits",
            "Smooth areas lower it; texture raises it.",
            "Smooth and textured areas do the same.",
            ["R5", "R8"],
            method="bounded-raster-diagnostics",
            maximum=8,
        ),
        metric(
            "Local detail",
            spatial.get("residual_rms"),
            "local-difference strength, gray levels",
            "Texture, noise and sharpening affect it.",
            "Detail and processing also affect it.",
            ["R10"],
            method="bounded-raster-diagnostics",
        ),
        metric(
            "8-pixel grid",
            None,
            "horizontal / vertical ratio",
            "JPEG and repeating edges can form grids.",
            "JPEG and repeating patterns can too.",
            ["R5", "R8"],
            method="bounded-raster-diagnostics",
        ),
        metric(
            "JPEG Q90 change",
            (spatial.get("recompression") or {}).get("luminance_mae"),
            "average gray-level change",
            "A lossy copy can change fine detail.",
            "The same encoding can change detail.",
            ["R5", "R8"],
            method="bounded-raster-diagnostics",
        ),
        metric(
            "Detector response",
            model.get("sigmoid_score"),
            "score / 1; uncalibrated",
            "High and low responses can occur.",
            "High and low responses can occur.",
            ["R2", "R3"],
            claim="MODEL_ORIGIN_SIGNAL",
            method="commfor-224" if any(f.get("method_id") == "commfor-224" for f in findings) else None,
            maximum=1,
        ),
        *(
            [
                metric(
                    "Secondary detector (DINOv3-L LoRA)",
                    secondary_model.get("sigmoid_score"),
                    "score / 1; uncalibrated 5-crop mean",
                    "High and low responses can occur.",
                    "High and low responses can occur.",
                    ["R2", "R17"],
                    claim="MODEL_ORIGIN_SIGNAL",
                    method="dinov3l-lora",
                    maximum=1,
                )
            ]
            if secondary_model
            else []
        ),
        metric(
            "Deep response range",
            None,
            "one image, four processing views",
            "Exports can shift the detector response.",
            "Processing can also shift the response.",
            ["R2", "R5"],
            claim="PROCESSING_SENSITIVITY",
        ),
    ]
    grid = spatial.get("block_grid")
    if grid:
        horizontal, vertical = grid["horizontal"]["ratio"], grid["vertical"]["ratio"]
        cards[4]["value"] = (
            (number(horizontal) if horizontal is not None else "Undefined")
            + " / "
            + (number(vertical) if vertical is not None else "Undefined")
        )
        cards[4]["units"] = "H / V; zero baseline is undefined"
    scores = [r["sigmoid_score"] for r in sensitivity.get("rows", [])]
    range_card = next((c for c in cards if c["title"] == "Deep response range"), None)
    if range_card is not None:
        if scores:
            range_card["value"] = number(min(scores)) + " to " + number(max(scores))
        else:
            requested = any(s["name"] == "stability" for s in analysis.get("stages", []))
            range_card["units"] = "Deep check not completed" if requested else "Deep check not requested"
    cards[3]["cells"] = spatial.get("cells", [])
    return cards
