"""Deterministic reader projection. No inference, image decoding or new origin policy."""

from .contracts import ReaderDocument
from .origin_summary import summarize_origin
from .report_findings import format_findings
from .report_validation import validate_links
from .verdict import verdict


def build_document(snapshot):
    from services.worker.reporting.reader import measurement_cards

    analysis = snapshot["analysis"]
    policy = snapshot.get("reader_policy", "investigation-reader-v1")
    revised = policy in ("investigation-reader-v2", "investigation-reader-v3", "investigation-reader-v4", "investigation-reader-v5")
    review = snapshot["review"]
    validate_links(
        analysis, review, require_references=True,
        require_finding_identity=snapshot.get("schema_version") in ("report-v10", "report-v11"),
    )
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

    def add_evidence(key, title, status, tone, observation, meaning, alternative, finding, refs):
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
        add_evidence(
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
        add_evidence(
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
    add_evidence(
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

    if measurement := by_claim.get("JPEG_COEFFICIENT_CONTEXT"):
        explanation = "Coefficient distributions describe compression. Ordinary re-exports can produce similar patterns."
        if measurement.get("method_version") == "jpeg-coefficients-v5":
            grid = measurement["value"]["shifted_grid_assessment"]
            if grid["phase"] is not None:
                x, y = grid["phase"]
                explanation = f"Possible earlier grid at ({x}, {y}) on a repeating 8-pixel grid. Absolute crop distance is unknown."
            elif grid["status"] == "UNSUPPORTED":
                explanation = "The image provided too little usable grid data. The earlier compression history is unknown."
            else:
                explanation = "An earlier JPEG grid could not be established. The number of saves is unknown."
        add_evidence(
            "jpeg-coefficients", "JPEG coefficient research", "Experimental measurements", "neutral",
            f"Read encoded coefficients from {len(measurement['value']['regions'])} regions.",
            explanation,
            "The aligned and shifted-grid measurements do not determine the number of saves.",
            measurement, ["R5", "R15"],
        )
    if correspondence := by_claim.get("REGION_CORRESPONDENCE"):
        count = len(correspondence["value"]["region_pairs"])
        add_evidence(
            "correspondences", "Geometric correspondence research",
            f"Candidate region pairs: {count}" if count else "No supported pair in this run", "neutral",
            "Measured local-feature matches under a geometric transform.",
            "Similar regions can occur naturally. Small and smooth edits can be missed.",
            "Compare with the earliest copy. These matches cannot determine which area came first.",
            correspondence, ["R16"],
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
        show_crop = policy not in ("investigation-reader-v4", "investigation-reader-v5") or "MODEL_ORIGIN_SIGNAL" in by_claim
        if show_crop and (geometry := value.get("model_input_geometry")):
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
    limitations = [
        "Pixel details and detector responses are clues about the file. They cannot identify its origin."
        if revised
        else "Pixel measurements and detector responses have no validated camera/AI decision boundary."
    ]
    stage_titles = {
        "integrity": "File integrity",
        "container": "File type and size",
        "metadata": "Editable file information",
        "c2pa": "Signed history",
        "technical": "Image detail",
        "cf224": "Detector response",
        "stability": "Detector processing comparison",
        "jpeg_coefficients": "JPEG coefficient research",
        "copy_move": "Geometric correspondence research",
    }
    for stage in analysis["stages"]:
        if stage["status"] != "COMPLETED":
            if revised:
                label = stage_titles.get(stage["name"], "A requested check")
                state = {
                    "NOT_APPLICABLE": "not applicable",
                    "UNSUPPORTED": "unavailable",
                    "ERROR": "unsuccessful",
                }.get(stage["status"], "incomplete") if stage["name"] in ("jpeg_coefficients", "copy_move") else (
                    "unavailable" if stage["status"] == "UNSUPPORTED" else "incomplete"
                )
                limitations.append(f"{label} was {state} for this report.")
                continue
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
    title = titles.get(decision["code"], decision["title"])
    explanation = decision["explanation"]
    next_step = (
        "Request the earliest available original and corroborate the source record and processing history."
    )
    tone = "red" if decision["color"] == "RED" else "amber" if decision["color"] == "AMBER" else "neutral"
    if revised:
        summary = summarize_origin(
            findings, analysis["status"], decision, analysis["stages"], legacy=policy == "investigation-reader-v2"
        )
        title, explanation, next_step = summary.title, summary.explanation, summary.next_step
        tone = "red" if summary.state == "LIKELY_AI_GENERATED" else "amber"
        for row in evidence:
            if row["tone"] == "red":
                row["tone"] = "amber" if tone == "amber" else "neutral"
        for item in exhibits:
            if item["kind"] == "processing":
                item["title"] = "How processing changed the detector response"
                item["caption"] = "Compared with the original. Every copy comes from the same image."
                for control in sensitivity["value"].get("controlled_tests", []):
                    if control["status"] == "COMPLETED":
                        label = {"resize75_png": "Resize only", "webp_q60": "WebP 60"}.get(
                            control["transform_id"]
                        )
                        if label:
                            item["responses"].append({"label": label, "score": control["sigmoid_score"]})
            elif item["kind"] == "coverage":
                item["title"] = "The area the detector is designed to read"
                item["caption"] = "The outline shows the center crop in the stored image orientation."
        regional = (technical or {}).get("value", {}).get("native_region_diagnostics", {})
        if regional.get("status") == "MEASURED":
            windows = [
                {"label": window["id"].replace("_", " ").capitalize(), "detail": window["residual_rms"]}
                for window in regional["regions"]
            ]
            highest = max(windows, key=lambda window: window["detail"])
            distinct = len({window["detail"] for window in windows}) > 1
            observation = (
                f"Most measured detail: {highest['label'].lower()}."
                if distinct
                else "The five areas had the same detail reading."
            )
            exhibits.insert(
                0,
                {
                    "exhibit_key": "native-regions",
                    "kind": "regions",
                    "title": "How detail varies across this image",
                    "caption": observation + " Texture, blur and compression can affect detail.",
                    "finding_ids": [technical["finding_id"]],
                    "reference_ids": ["R5", "R8"],
                    "regions": windows,
                },
            )
    if policy in ("investigation-reader-v4", "investigation-reader-v5"):
        for row in evidence:
            if row["evidence_key"] == "editable-tags" and row["status"] == "0 selected fields":
                row["status"] = "No selected tags found"
    detector_status = None
    decision_policy = None
    if policy == "investigation-reader-v5":
        decision_policy = (
            "AI detected requires a verified record from a trusted signer that explicitly declares AI creation. "
            "Conflicting or insufficient source evidence leaves the verdict Unclear. The model and image checks provide context."
        )
        detector_stage = next((s for s in analysis["stages"] if s["name"] == "cf224"), {})
        signal = by_claim.get("MODEL_ORIGIN_SIGNAL")
        if signal:
            if detector_stage.get("status") != "COMPLETED":
                raise ValueError("REPORT_DETECTOR_STAGE_MISMATCH")
            score = signal["value"]["sigmoid_score"]
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
                raise ValueError("REPORT_DETECTOR_RESPONSE_INVALID")
            detector_status = "Experimental response recorded"
            add_evidence(
                "detector",
                "AI detector",
                f"Model response {score:.6g} on a 0–1 scale",
                "neutral",
                "CF-224 measured the uploaded image. Higher responses indicate a stronger AI-generation signal from the model.",
                "This score has no validated cutoff for deciding the origin of this image.",
                "Image processing can change the response. Compare the signed source history.",
                signal,
                ["R2", "R6"],
            )
        else:
            detector_status = {
                "UNSUPPORTED": "Unavailable for this inspection",
                "ERROR": "Check failed",
                "CANCELLED": "Check cancelled",
                "NOT_APPLICABLE": "Check does not apply",
            }.get(detector_stage.get("status"), "No completed model result")
        format_findings(evidence, by_claim)
    used = {r for item in evidence + exhibits + measured for r in item["reference_ids"]}
    document = ReaderDocument.model_validate(
        {
            "policy": policy,
            "detector_status": detector_status,
            "decision_policy": decision_policy,
            "title": title,
            "explanation": explanation,
            "tone": "amber" if decision["code"] == "INCONCLUSIVE" else tone,
            "trust": trust,
            "next_step": next_step,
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
