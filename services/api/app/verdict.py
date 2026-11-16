"""Explicit origin verdicts with finding-linked declaration scope; no fabricated classifier threshold."""

from .contracts import OriginVerdict
from .source_types import PREFIXES, generative_declaration

POLICY_ID = "origin-verdict-v1"


def source_term(value):
    if not isinstance(value, str):
        return None
    return next((value[len(prefix) :] for prefix in PREFIXES if value.startswith(prefix)), None)


def verdict(findings, status="COMPLETED") -> OriginVerdict:
    base = {
        "policy_id": POLICY_ID,
        "code": "INCONCLUSIVE",
        "title": "Inconclusive — AI or camera origin is not established",
        "explanation": "The completed checks cannot reliably determine whether this image was AI generated or camera captured. No validated model decision threshold is available.",
        "color": "AMBER",
        "finding_ids": [],
        "reference_ids": ["R1", "R2", "R3"],
        "limitations": [
            "A signed or editable declaration is a statement about source history, not independent verification of every pixel or depicted event.",
            "A low detector score, missing metadata, or successful integrity check does not prove the absence of AI.",
        ],
    }
    if status in ("QUEUED", "RUNNING"):
        return OriginVerdict(
            **{
                **base,
                "code": "PENDING",
                "title": "Verdict pending",
                "explanation": "Wait for the requested checks to finish. A queued or unfinished test is not evidence for or against AI origin.",
                "color": "GRAY",
                "reference_ids": [],
            }
        )
    generation, editing, capture, editable = [], [], [], []
    for finding in findings:
        value, identifier = finding["value"], finding["finding_id"]
        if finding["claim_type"] == "METADATA_DECLARED":
            for name, text in value.get("fields", {}).items():
                if name.split(":")[-1] == "DigitalSourceType" and generative_declaration(str(text)):
                    editable.append(identifier)
        if finding["claim_type"] != "PROVENANCE_PRESENCE" or value.get("validation") != "VALID":
            continue
        for assertion in value.get("assertions", []):
            for action in assertion.get("actions", []):
                term = source_term(action.get("digitalSourceType"))
                item = (identifier, value.get("trust", "UNASSESSED"))
                if term == "trainedAlgorithmicMedia":
                    generation.append(item)
                elif term == "compositeWithTrainedAlgorithmicMedia":
                    editing.append(item)
                elif term in ("digitalCapture", "computationalCapture"):
                    capture.append(item)
    if generation or editing:
        items = generation or editing
        trusted = any(trust == "TRUSTED_UNDER_POLICY" for _, trust in items)
        return OriginVerdict(
            **{
                **base,
                "code": "AI_GENERATION_DECLARED" if generation else "AI_EDITING_DECLARED",
                "title": "AI generation declared"
                if generation
                else "AI editing declared — may include camera content",
                "explanation": "A signed history record attached to this file says the picture was "
                + (
                    "created using generative AI."
                    if generation
                    else "edited using generative AI, such as adding or replacing parts of the picture. This does not mean the whole image was generated."
                )
                + (
                    " The signature matches this file, and the signer is trusted under the configured policy."
                    if trusted
                    else " The signature matches this file. The signer is not trusted under the configured policy; check the declaration against the original source."
                ),
                "color": "RED",
                "finding_ids": sorted({i for i, _ in items}),
                "reference_ids": ["R1", "R7"],
                "signer_trust": "TRUSTED_UNDER_POLICY"
                if trusted
                else "UNTRUSTED"
                if any(trust == "UNTRUSTED" for _, trust in items)
                else "UNASSESSED",
            }
        )
    if editable:
        return OriginVerdict(
            **{
                **base,
                "code": "AI_USE_UNVERIFIED",
                "title": "AI use declared in editable information — unverified",
                "explanation": "An editable source tag says generative AI was used. The declaration can be changed or copied, so it does not establish AI origin on its own.",
                "finding_ids": sorted(set(editable)),
                "reference_ids": ["R4", "R7"],
            }
        )
    trusted_capture = [i for i, trust in capture if trust == "TRUSTED_UNDER_POLICY"]
    if trusted_capture:
        return OriginVerdict(
            **{
                **base,
                "code": "CAMERA_CAPTURE_DECLARED",
                "title": "Camera capture declared by a trusted signer",
                "explanation": "A valid signed record from a signer trusted under this policy declares capture from real life. This supports camera capture; it does not establish that AI editing never occurred later or that the depicted event is true.",
                "color": "BLUE",
                "finding_ids": sorted(set(trusted_capture)),
                "reference_ids": ["R1", "R7"],
                "signer_trust": "TRUSTED_UNDER_POLICY",
            }
        )
    if capture:
        base.update(
            explanation="A valid record declares camera capture, but its signer is not trusted under this policy. This is insufficient to establish camera origin or exclude AI editing.",
            finding_ids=sorted({i for i, _ in capture}),
            reference_ids=["R1", "R7"],
            signer_trust="UNTRUSTED" if any(trust == "UNTRUSTED" for _, trust in capture) else "UNASSESSED",
        )
    return OriginVerdict(**base)
