"""Typed origin verdicts. Every decision links the completed findings that produced it."""

from .contracts import OriginVerdict
from .source_types import PREFIXES, generative_declaration

LEGACY_POLICY_ID = "origin-verdict-v1"
POLICY_ID = "origin-verdict-v2"


def source_term(value):
    if not isinstance(value, str):
        return None
    return next((value[len(prefix) :] for prefix in PREFIXES if value.startswith(prefix)), None)


def legacy_verdict(findings, status="COMPLETED") -> OriginVerdict:
    """Declaration-only policy frozen for analyses queued under origin-verdict-v1."""
    base = {
        "policy_id": LEGACY_POLICY_ID,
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


# CF-224 operating bands for origin-verdict-v2, chosen from the frozen development stress campaign
# (docs/implementation_reports/detection-hardening-20261118: 104 camera and 104 generated variants of
# 16 parents). There the detector is high-precision and low-recall: camera variants reached 0.60 three
# times (one WebP and two additive-noise copies) and 0.85 twice (noise only), while most generated
# variants scored low. LOW therefore never supports camera capture. These are development operating
# points, not calibrated probabilities or deployment error rates.
# DINOv3-L LoRA (secondary) uses the same descriptive bands for triage alignment; NB-9 measured
# 1% R-cal target at ~0.42 sigmoid (5.8% observed T3 FPR), so secondary-only responses always route
# through review rather than independent high-confidence flagging.
BANDS = (("STRONG", 0.85), ("ELEVATED", 0.60), ("WEAK", 0.40))
CAMERA_EXPOSURE_TAGS = ("ExposureTime", "FNumber", "ISO")
DETECTOR_REFERENCES = ["R2", "R3", "R8"]
DUAL_DETECTOR_REFERENCES = ["R2", "R3", "R8", "R17"]
DETECTOR_LIMIT = (
    "Detector bands come from a small development stress test. They are operating points, not calibrated "
    "probabilities. Detectors miss many generated images, especially after JPEG compression or added noise."
)


def detector_band(score):
    if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
        return None
    return next((name for name, floor in BANDS if score >= floor), "LOW")


def _detector_agreement(primary_band, secondary_band):
    if primary_band and secondary_band:
        p_high = primary_band in ("STRONG", "ELEVATED")
        s_high = secondary_band in ("STRONG", "ELEVATED")
        if p_high and s_high:
            return "BOTH_ELEVATED"
        if primary_band == "LOW" and secondary_band == "LOW":
            return "BOTH_LOW"
        if p_high and not s_high:
            return "PRIMARY_ONLY"
        if s_high and not p_high:
            return "SECONDARY_ONLY"
        return "SPLIT_SIGNAL"
    if primary_band or secondary_band:
        return "SINGLE_DETECTOR"
    return "UNAVAILABLE"


def camera_exif(metadata):
    """Make, Model and one exposure setting: an editable, camera-style declaration."""
    if not metadata:
        return False
    names = {
        key.split(":")[-1]
        for key, value in metadata["value"].get("fields", {}).items()
        if str(value).strip()
    }
    return {"Make", "Model"} <= names and any(tag in names for tag in CAMERA_EXPOSURE_TAGS)


def persistent_response(sensitivity):
    """At least three quarters of repeated processed views stay at or above 0.5."""
    rows = [row.get("sigmoid_score") for row in (sensitivity or {}).get("value", {}).get("rows", [])]
    rows = [r for r in rows if isinstance(r, (int, float)) and not isinstance(r, bool)]
    return len(rows) >= 2 and sum(r >= 0.5 for r in rows) * 4 >= len(rows) * 3


def verdict(findings, status="COMPLETED", policy=POLICY_ID) -> OriginVerdict:
    """origin-verdict-v2: signed declarations first, then generator traces, then paired detector bands."""
    if policy != POLICY_ID:
        return legacy_verdict(findings, status)
    declared = legacy_verdict(findings, status)
    result = {**declared.model_dump(), "policy_id": POLICY_ID}
    if declared.code == "PENDING":
        return OriginVerdict(**result)

    by_claim = {}
    for finding in findings:
        by_claim.setdefault(finding["claim_type"], finding)
    signals = [f for f in findings if f["claim_type"] == "MODEL_ORIGIN_SIGNAL"]
    signal = next((f for f in signals if f.get("method_id") != "dinov3l-lora"), None)
    secondary = next((f for f in signals if f.get("method_id") == "dinov3l-lora"), None)
    traces = by_claim.get("GENERATOR_TRACE")
    sensitivity = by_claim.get("PROCESSING_SENSITIVITY")
    score = signal["value"].get("sigmoid_score") if signal else None
    sec_score = secondary["value"].get("sigmoid_score") if secondary else None
    band = detector_band(score)
    sec_band = detector_band(sec_score)
    agreement = _detector_agreement(band, sec_band)
    result.update(
        detector_band=band,
        detector_score=float(score) if band else None,
        secondary_detector_band=sec_band,
        secondary_detector_score=float(sec_score) if sec_band else None,
        detector_agreement=agreement,
    )
    if declared.code in ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED"):
        # Signed declarations decide; the detector scores are recorded but never override them.
        return OriginVerdict(**result)
    primary_responsive = band in ("STRONG", "ELEVATED", "WEAK")
    secondary_responsive = sec_band in ("STRONG", "ELEVATED", "WEAK")
    responsive = primary_responsive or secondary_responsive
    detector_ids = ([signal["finding_id"]] if band else []) + ([secondary["finding_id"]] if sec_band else [])
    persistent = band is not None and persistent_response(sensitivity)
    if sensitivity and band:
        detector_ids.append(sensitivity["finding_id"])
    detector_refs = DUAL_DETECTOR_REFERENCES if sec_band else DETECTOR_REFERENCES
    trace_value = traces["value"] if traces else {}
    metadata = by_claim.get("METADATA_DECLARED")
    tagged = {
        source_term(str(text))
        for name, text in (metadata["value"].get("fields", {}) if metadata else {}).items()
        if name.split(":")[-1] == "DigitalSourceType"
    }
    trace_ids = [traces["finding_id"]] if trace_value.get("generation_traces", 0) > 0 else []
    if "trainedAlgorithmicMedia" in tagged:
        trace_ids.append(metadata["finding_id"])
    generated = bool(trace_ids)
    editing_ids = sorted(
        ([metadata["finding_id"]] if "compositeWithTrainedAlgorithmicMedia" in tagged else [])
        + ([traces["finding_id"]] if trace_value.get("editing_traces", 0) > 0 else [])
    )
    camera = camera_exif(metadata)
    signed = [f for f in findings if f["claim_type"] != "METADATA_DECLARED"]
    signed_camera = legacy_verdict(signed, status)
    if signed_camera.code == "CAMERA_CAPTURE_DECLARED":
        declared = signed_camera
        result.update(
            declared.model_dump(),
            policy_id=POLICY_ID,
            detector_band=band,
            detector_score=float(score) if band else None,
            secondary_detector_band=sec_band,
            secondary_detector_score=float(sec_score) if sec_band else None,
            detector_agreement=agreement,
        )
    if band and sec_band:
        note = (
            f" Soko-786 scored {score:.2f} ({band.lower()} response) and "
            f"DINOv3-L LoRA scored {sec_score:.2f} ({sec_band.lower()} response) on a 0 to 1 scale."
        )
    elif band:
        note = f" The AI detector scored {score:.2f} on a 0 to 1 scale ({band.lower()} response)."
    elif sec_band:
        note = (
            f" DINOv3-L LoRA (secondary detector) scored {sec_score:.2f} on a 0 to 1 scale "
            f"({sec_band.lower()} response); Soko-786 did not run."
        )
    else:
        note = " No AI detector result is available for this image."
    if responsive:
        result["model_decision"] = "DEVELOPMENT_OPERATING_POINT"
    limitations = [DETECTOR_LIMIT, *declared.limitations]

    def flag(code, title, color, explanation, ids, references=detector_refs):
        result.update(
            code=code, title=title, color=color, explanation=explanation,
            finding_ids=sorted(set(ids)), reference_ids=references, limitations=limitations,
        )
        return OriginVerdict(**result)

    if declared.code == "CAMERA_CAPTURE_DECLARED":
        secondary_conflict = sec_band == "STRONG" or (
            sec_band in ("ELEVATED", "WEAK") and band in ("STRONG", "ELEVATED", "WEAK")
        )
        if band in ("STRONG", "ELEVATED") or secondary_conflict or generated:
            cause = (
                "generator traces were found in its metadata"
                if generated
                else "both AI detectors responded"
                if (band in ("STRONG", "ELEVATED", "WEAK") and sec_band in ("STRONG", "ELEVATED", "WEAK"))
                else "the AI detector responded strongly"
            )
            return flag(
                "EVIDENCE_CONFLICT",
                "Conflicting evidence — signed camera record versus AI indicators",
                "AMBER",
                f"A trusted signed record declares camera capture, but {cause}. Later AI editing, a mislabeled "
                "record or a detector error could each explain this." + note,
                [*declared.finding_ids, *detector_ids, *trace_ids],
                sorted({"R1", "R7", *detector_refs}),
            )
        return OriginVerdict(**result)

    if generated:
        source = (
            "contains a generation recipe written by AI image software, such as prompt, sampler and seed settings"
            if trace_value.get("structured_recipe")
            else "names an AI image generator or labels the image as AI-generated"
        )
        agreement_note = (
            " Both AI detectors agree."
            if (primary_responsive and secondary_responsive)
            else " The AI detector agrees."
            if responsive
            else " Low detector scores do not outweigh this, because detectors miss many generated images."
            if (band and sec_band)
            else " A low detector score does not outweigh this, because the detector misses many generated images."
            if (band or sec_band)
            else ""
        )
        responsive_ids = (
            ([signal["finding_id"]] if primary_responsive else [])
            + ([secondary["finding_id"]] if secondary_responsive else [])
            + ([sensitivity["finding_id"]] if sensitivity and primary_responsive else [])
        )
        return flag(
            "AI_GENERATION_LIKELY",
            "Likely AI-generated",
            "RED",
            f"This file's metadata {source}. Camera capture does not write these entries.{agreement_note}{note}"
            " Metadata can be copied or forged, so confirm with the original source when the stakes are high.",
            [*trace_ids, *responsive_ids],
            sorted({"R4", "R7", *detector_refs}),
        )

    dual_corroborated = sec_band in ("STRONG", "ELEVATED")
    dual_pair_likely = band == "WEAK" and sec_band == "STRONG" and not camera
    if band == "STRONG" or (band == "ELEVATED" and (not camera or persistent or dual_corroborated)) or dual_pair_likely:
        corroboration = (
            " Both Soko-786 and DINOv3-L LoRA responded to this image."
            if (band and dual_corroborated)
            else " Soko-786 flagged this image while the secondary DINOv3-L LoRA detector scored lower; confirm with the original source."
            if (band in ("STRONG", "ELEVATED") and sec_band in ("LOW", "WEAK"))
            else ""
        )
        return flag(
            "AI_GENERATION_LIKELY",
            "Likely AI-generated",
            "RED",
            "The AI detector responded strongly to this image."
            + corroboration
            + note
            + (" The response persisted across processed copies." if persistent else "")
            + (" The file carries camera-style tags, but tags are editable and can be copied." if camera else "")
            + " No signed source record contradicts this result.",
            detector_ids,
        )

    if editing_ids:
        responsive_ids = (
            ([signal["finding_id"]] if primary_responsive else [])
            + ([secondary["finding_id"]] if secondary_responsive else [])
            + ([sensitivity["finding_id"]] if sensitivity and primary_responsive else [])
        )
        return flag(
            "AI_USE_UNVERIFIED",
            "AI editing indicated in editable information — unverified",
            "AMBER",
            "An editable source label says generative AI was used to edit this image. Parts of the picture may "
            "still come from a camera, and labels can be changed or copied." + note,
            [*editing_ids, *responsive_ids],
            sorted({"R4", "R7", *detector_refs}),
        )

    secondary_review = sec_band in ("STRONG", "ELEVATED") or (sec_band == "WEAK" and not camera)
    if band == "ELEVATED" or (band == "WEAK" and (not camera or persistent or secondary_responsive)) or secondary_review:
        lead_msg = (
            "The secondary DINOv3-L LoRA detector responded towards AI generation, while Soko-786 scored lower — independent review is recommended."
            if (sec_band in ("STRONG", "ELEVATED", "WEAK") and band == "LOW")
            else "The secondary DINOv3-L LoRA detector responded towards AI generation; Soko-786 was unavailable."
            if (sec_band in ("STRONG", "ELEVATED", "WEAK") and band is None)
            else "The AI detector leaned towards AI generation, but not strongly enough to flag this image on its own."
        )
        return flag(
            "AI_SIGNAL_REVIEW",
            "Possibly AI-generated — review recommended",
            "AMBER",
            lead_msg
            + note
            + (" Camera-style tags are present; they are editable but weigh against generation." if camera else "")
            + " Obtain the earliest copy and its source history before relying on it.",
            detector_ids,
        )

    if band or sec_band:
        lead = declared.explanation if declared.finding_ids else (
            "The completed checks found no AI indicator strong enough to flag this image."
        )
        result.update(
            explanation=lead + note
            + " A low or moderate detector score does not prove camera capture; detectors miss many generated images.",
            finding_ids=sorted(set(declared.finding_ids) | set(detector_ids)),
            reference_ids=sorted(set(declared.reference_ids) | set(detector_refs)),
            limitations=limitations,
        )
    return OriginVerdict(**result)
