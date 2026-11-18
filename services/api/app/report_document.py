"""Deterministic reader projection. No inference, image decoding or new origin policy."""

from .contracts import ReaderDocument
from .report_validation import validate_links
from .verdict import verdict


def build_document(snapshot):
    from services.worker.reporting.reader import measurement_cards

    analysis = snapshot["analysis"]
    review = snapshot["review"]
    validate_links(analysis, review, require_references=True)
    findings = analysis["findings"]
    by_claim = {f["claim_type"]: f for f in findings}
    decision = analysis["assessment"].get("verdict") or verdict(findings, analysis["status"]).model_dump()
    provenance = by_claim.get("PROVENANCE_PRESENCE")
    metadata = by_claim.get("METADATA_DECLARED")
    integrity = by_claim.get("BYTE_INTEGRITY")
    technical = next((f for f in findings if f["method_id"] == "bounded-raster-diagnostics"), None)
    sensitivity = by_claim.get("PROCESSING_SENSITIVITY")
    titles = {
        "INCONCLUSIVE": "Origin unresolved",
        "AI_EDITING_DECLARED": "AI editing declared",
        "AI_GENERATION_DECLARED": "AI generation declared",
        "CAMERA_CAPTURE_DECLARED": "Camera capture declared",
        "AI_USE_UNVERIFIED": "AI use needs verification",
    }
    trust = {
        "TRUSTED_UNDER_POLICY": "Signer trusted under this policy",
        "UNTRUSTED": "Signer not trusted under this policy",
        "UNASSESSED": "Signer trust not assessed",
    }.get((provenance or {}).get("value", {}).get("trust"), "Signer trust not assessed")
    evidence = []

    def row(key, title, status, tone, observation, meaning, alternative, finding, refs):
        if finding:
            evidence.append(
                {
                    "evidence_key": key,
                    "title": title,
                    "status": status,
                    "tone": tone,
                    "observation": observation,
                    "interpretation": meaning,
                    "alternative": alternative,
                    "finding_ids": [finding["finding_id"]],
                    "reference_ids": refs,
                    "methods": [finding["method_id"] + " / " + finding["method_version"]],
                }
            )

    if provenance:
        value = provenance["value"]
        valid = value.get("validation") == "VALID"
        declared = decision["code"] in ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED")
        status = (
            "Signed AI declaration"
            if valid and declared
            else "Signature matches file"
            if valid
            else "No attached record found"
            if value.get("presence") == "ABSENT"
            else "Record needs review"
        )
        row(
            "source-record",
            "Signed source history",
            status,
            "red"
            if valid and declared
            else "green"
            if valid
            else "neutral"
            if value.get("presence") == "ABSENT"
            else "amber",
            status + ". " + trust + "." if valid else status + ".",
            "The record declares generative creation or editing; its signer and stated scope still matter."
            if valid and declared
            else "A matching signature connects a record to this file; it does not verify the depicted event."
            if valid
            else "Missing or unvalidated credentials do not establish camera capture or AI generation.",
            "Signed statements may need independent source corroboration. Sharing can also remove credentials.",
            provenance,
            ["R1", "R7"],
        )
    if metadata:
        ai = decision["code"] == "AI_USE_UNVERIFIED"
        row(
            "editable-tags",
            "Editable source tags",
            "AI use declared in a tag"
            if ai
            else f"{len(metadata['value'].get('fields', {}))} selected fields",
            "amber" if ai else "neutral",
            "An editable metadata tag declares generative AI use."
            if ai
            else "Only allowlisted camera and software fields were inspected.",
            "Tags can be changed, copied or removed; they need corroboration.",
            "Camera photographs can lose tags, and generated images can carry camera-like tags.",
            metadata,
            ["R4", "R7"],
        )
    row(
        "original-integrity",
        "Original-file handling",
        "Stored bytes match",
        "green",
        "The stored original matches its upload digest.",
        "This checks file handling since upload; it does not establish the image's source.",
        "Byte integrity and scene authenticity are different questions.",
        integrity,
        ["R13"],
    )

    exhibits = []
    if sensitivity and sensitivity["value"].get("rows"):
        names = {
            "original": "Original",
            "jpeg_q90": "JPEG 90",
            "jpeg_q70": "JPEG 70",
            "resize75_jpeg90": "Resized + JPEG",
        }
        exhibits.append(
            {
                "exhibit_key": "processing",
                "kind": "processing",
                "title": "Does processing change the detector response?",
                "caption": "Four related views of one image. The 0-1 response is uncalibrated, with no origin cutoff. Recipe: "
                + sensitivity["value"]["recipe_id"]
                + ".",
                "finding_ids": [sensitivity["finding_id"]],
                "reference_ids": ["R2", "R5"],
                "responses": [
                    {"label": names.get(r["transform_id"], r["transform_id"]), "score": r["sigmoid_score"]}
                    for r in sensitivity["value"]["rows"]
                ],
            }
        )
    if technical:
        value = technical["value"]
        if geometry := value.get("model_input_geometry"):
            region = geometry["encoded_region"]
            exhibits.append(
                {
                    "exhibit_key": "coverage",
                    "kind": "coverage",
                    "title": "How much of the frame does the model consider?",
                    "caption": "Geometric center-crop coverage in the encoded orientation. Resampling mixes neighboring pixels. This diagram is not an AI location map or proof the model ran.",
                    "finding_ids": [technical["finding_id"]],
                    "reference_ids": ["R6"],
                    "coverage": {
                        "width": geometry["encoded_size"][0],
                        "height": geometry["encoded_size"][1],
                        "x": region["x"],
                        "y": region["y"],
                        "crop_width": region["width"],
                        "crop_height": region["height"],
                        "fraction": geometry["geometric_area_fraction"],
                    },
                }
            )
        multiscale = value.get("multiscale_diagnostics") or {}
        if multiscale.get("status") == "MEASURED" and multiscale.get("detail_energy_fraction") is not None:
            exhibits.append(
                {
                    "exhibit_key": "detail",
                    "kind": "detail",
                    "title": "Detail at three native pixel scales",
                    "caption": "Mean-square Haar coefficients from one native center region. Texture, sharpening and compression affect both camera and generated images. No origin threshold.",
                    "finding_ids": [technical["finding_id"]],
                    "reference_ids": ["R14", "R8"],
                    "bands": [
                        {
                            "label": str(r["native_support_pixels"]) + " px",
                            "x": r["mean_square"]["x_detail"],
                            "y": r["mean_square"]["y_detail"],
                            "diagonal": r["mean_square"]["diagonal"],
                        }
                        for r in multiscale["levels"]
                    ],
                }
            )
    measured = []
    for metric in measurement_cards(analysis):
        if metric["title"] == "Deep response range" or not metric["findings"]:
            continue
        ids = [findings[int(label[1:]) - 1]["finding_id"] for label in metric["findings"]]
        measured.append(
            {
                "title": metric["title"],
                "value": metric["value"],
                "units": metric["units"],
                "camera": metric["camera"],
                "generated": metric["ai"],
                "finding_ids": ids,
                "reference_ids": metric["references"],
            }
        )
    limitations = ["Pixel measurements and detector responses have no validated camera/AI decision boundary."]
    for stage in analysis["stages"]:
        if stage["status"] != "COMPLETED":
            limitations.append(
                stage["name"]
                + ": "
                + stage["status"].lower()
                + " ("
                + (stage.get("reason_code") or "no completed finding")
                + ")."
            )
    notes = ([snapshot["reviewer_note"]] if snapshot.get("reviewer_note") else []) + [
        n["text"] for n in (snapshot.get("case_context") or {}).get("notes", [])
    ]
    used = {r for item in evidence + exhibits + measured for r in item["reference_ids"]}
    document = ReaderDocument.model_validate(
        {
            "title": titles.get(decision["code"], decision["title"]),
            "explanation": decision["explanation"],
            "tone": "red"
            if decision["color"] == "RED"
            else "amber"
            if decision["color"] == "AMBER" or decision["code"] == "INCONCLUSIVE"
            else "neutral",
            "trust": trust,
            "next_step": "Request the earliest available original and corroborate the source record and processing history.",
            "evidence": evidence,
            "exhibits": exhibits,
            "measurements": measured,
            "limitations": limitations,
            "references": sorted(
                [r for r in review["references"] if r["reference_id"] in used],
                key=lambda r: int(r["reference_id"][1:]),
            ),
            "notes": notes,
            "deep_requested": any(s["name"] == "stability" for s in analysis["stages"]),
        }
    )
    validate_document(document, analysis)
    return document


def validate_document(document, analysis):
    ids = {f["finding_id"] for f in analysis["findings"]}
    refs = {r.reference_id for r in document.references}
    for item in document.evidence + document.exhibits + document.measurements:
        if (
            not item.finding_ids
            or not set(item.finding_ids) <= ids
            or not item.reference_ids
            or not set(item.reference_ids) <= refs
        ):
            raise ValueError("UNRESOLVED_READER_EVIDENCE")
    if any(e.tone == "red" for e in document.evidence):
        decision = (
            analysis["assessment"].get("verdict")
            or verdict(analysis["findings"], analysis["status"]).model_dump()
        )
        if decision["code"] not in ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED"):
            raise ValueError("INVALID_READER_ORIGIN_FLAG")


def snapshot_document(snapshot):
    document = ReaderDocument.model_validate(snapshot["reader_document"])
    validate_document(document, snapshot["analysis"])
    if document != build_document(snapshot):
        raise ValueError("READER_DOCUMENT_MISMATCH")
    return document
