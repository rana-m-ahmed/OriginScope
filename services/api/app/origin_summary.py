"""Plain-language results for the current declaration-based evidence policy."""

from .contracts import OriginSummary
from .verdict import source_term


def summarize_origin(findings, status, decision, stages=(), *, legacy=False) -> OriginSummary:
    if status in ("QUEUED", "RUNNING"):
        return OriginSummary(
            state="PENDING",
            title="Checks in progress",
            explanation="We’re examining the file and its source information.",
            next_step="Keep this tab open for the result.",
        )
    intact = any(f["claim_type"] == "BYTE_INTEGRITY" for f in findings)
    trusted = [
        f
        for f in findings
        if f["claim_type"] == "PROVENANCE_PRESENCE"
        and f["value"].get("validation") == "VALID"
        and f["value"].get("trust") == "TRUSTED_UNDER_POLICY"
    ]
    incomplete = {
        f["finding_id"] for f in trusted
        if (f["value"].get("checks") or {}).get("action_coverage") == "INCOMPLETE"
    }
    generation, competing = set(), set()
    for f in trusted:
        for assertion in f["value"].get("assertions", []):
            for action in assertion.get("actions", []):
                term = source_term(action.get("digitalSourceType"))
                if term == "trainedAlgorithmicMedia" and action.get("action") == "c2pa.created":
                    generation.add(f["finding_id"])
                if term in ("digitalCapture", "computationalCapture", "compositeWithTrainedAlgorithmicMedia"):
                    competing.add(f["finding_id"])
    signals = [f for f in findings if f["claim_type"] == "MODEL_ORIGIN_SIGNAL"]
    signal_ids = {f["finding_id"] for f in signals}
    cf_stage = next((stage for stage in stages if stage["name"] == "cf224"), {})
    dinov3_stage = next((stage for stage in stages if stage["name"] == "dinov3"), {})
    if len(signals) >= 2:
        detector_note = "Both AI detectors returned experimental responses."
    elif signals:
        detector_note = "The detector returned an experimental response."
    elif cf_stage.get("status") == "UNSUPPORTED" and dinov3_stage.get("status") in (None, "UNSUPPORTED"):
        detector_note = "The AI detector did not run on this image."
    else:
        detector_note = "There is no completed AI detector result for this image."
    if status in ("COMPLETED", "PARTIAL") and intact and generation and not competing and not incomplete:
        return OriginSummary(
            state="LIKELY_AI_GENERATED",
            title="Likely AI-generated" if legacy else "AI detected",
            explanation="A trusted, signed source record says this image was created with AI."
            + ("" if legacy else " " + detector_note),
            next_step="Read the source record before relying on the image.",
            finding_ids=sorted(generation | (signal_ids if signals and not legacy else set())),
        )
    scored = {
        "AI_GENERATION_LIKELY": (
            "LIKELY_AI_GENERATED", "Likely AI-generated",
            "Treat this image as AI-generated unless its original source shows otherwise.",
        ),
        "AI_SIGNAL_REVIEW": (
            "POSSIBLY_AI_GENERATED", "Possibly AI-generated",
            "Ask for the earliest available copy and its source history before relying on it.",
        ),
        "EVIDENCE_CONFLICT": (
            "CONFLICTING", "Conflicting evidence",
            "Compare the signed source record with the original publisher before relying on the image.",
        ),
    }
    current = not legacy and decision.get("policy_id") == "origin-verdict-v2"
    if current and not (generation and competing) and not incomplete:
        # A valid signature that declares AI is strong evidence even when its signer is not on the trust
        # list: false declarations of AI are rare, and the signer is named in the explanation.
        scored["AI_GENERATION_DECLARED"] = (
            "LIKELY_AI_GENERATED", "Likely AI-generated",
            "Read the signed source record and check who signed it before relying on the image.",
        )
        scored["AI_EDITING_DECLARED"] = (
            "POSSIBLY_AI_GENERATED", "AI editing declared",
            "Parts of the picture may come from a camera. Read the signed record to see what was changed.",
        )
    if not legacy and status in ("COMPLETED", "PARTIAL") and decision["code"] in scored:
        state, title, next_step = scored[decision["code"]]
        return OriginSummary(
            state=state,
            title=title,
            explanation=decision["explanation"],
            next_step=next_step,
            finding_ids=decision["finding_ids"],
        )
    linked = decision["finding_ids"]
    if generation and competing:
        reason = "Trusted source records describe different kinds of image creation."
        linked = sorted(generation | competing)
    elif incomplete:
        reason = "The signed action history could only be read in part."
        linked = sorted(incomplete)
    elif decision["code"] == "AI_GENERATION_DECLARED":
        reason = "A source record reports AI use. The completed checks couldn’t verify how the whole image was made."
    elif decision["code"] == "AI_EDITING_DECLARED":
        reason = "A source record reports AI editing. The original may still come from a camera."
    elif decision["code"] == "AI_USE_UNVERIFIED":
        reason = "An editable file tag mentions AI use. A tag can be changed or copied."
    elif decision["code"] == "CAMERA_CAPTURE_DECLARED":
        reason = "A trusted record reports camera capture. Later edits remain possible."
    elif status in ("FAILED", "CANCELLED"):
        reason = "The inspection ended before it had enough evidence."
    elif signals and (decision.get("detector_band") or decision.get("secondary_detector_band")):
        reason = "The detector did not respond strongly enough to flag this image. A low score does not prove camera capture."
    elif signals:
        reason = "The detector ran, but its response alone cannot establish where this image came from."
    else:
        reason = "The available checks couldn’t establish how this image was made."
    if not legacy:
        if signals:
            linked = sorted(set(linked) | signal_ids)
        if not reason.startswith("The detector "):
            reason = f"{reason} {detector_note}"
    return OriginSummary(
        state="UNSURE",
        title="We aren’t sure about this one" if legacy else "Unclear",
        explanation=reason,
        next_step="Ask for the earliest available copy and its source history.",
        finding_ids=linked,
    )
