"""Reader-facing report semantics: colors name evidence scope, never an invented AI threshold."""

import base64
import hashlib
import io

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
