"""Deterministic reader projection. No inference, image decoding or new origin policy."""

from .contracts import ReaderDocument
from .origin_summary import summarize_origin
from .report_findings import format_findings
from .report_validation import validate_links
from .verdict import legacy_verdict as verdict

CHECK_TITLES = {
    "integrity": "Uploaded-file integrity",
    "container": "File type and dimensions",
    "metadata": "Camera and software details",
    "generator_traces": "AI generator traces",
    "c2pa": "Signed source history",
    "technical": "Image measurements",
    "cf224": "CF-224 AI detector",
    "dinov3": "DINOv3-L LoRA AI detector",
    "stability": "Detector processing comparison",
    "jpeg_coefficients": "JPEG compression patterns",
    "copy_move": "Repeated image areas",
}
CHECK_METHODS = {
    "metadata": {"exiftool-allowlist"},
    "generator_traces": {"generator-traces"},
    "c2pa": {"c2pa-reader"},
    "technical": {"bounded-raster-diagnostics"},
    "cf224": {"commfor-224"},
    "dinov3": {"dinov3l-lora"},
    "stability": {"cf224-processing-stability"},
    "jpeg_coefficients": {"jpeg_coefficients"},
    "copy_move": {"copy_move"},
}
INCOMPLETE_CHECK_RESULTS = {
    "UNSUPPORTED": "This check was not available. It gives no evidence for or against image origin.",
    "NOT_APPLICABLE": "This check does not apply to this file.",
    "ERROR": "This check did not complete successfully.",
    "CANCELLED": "This check was cancelled before it produced a result.",
    "QUEUED": "This check had not started when the report was saved.",
    "RUNNING": "This check was still running when the report was saved.",
}


def build_checks(analysis, evidence, review, policy):
    findings = analysis["findings"]
    finding_by_id = {finding["finding_id"]: finding for finding in findings}
    evidence_by_finding = {
        finding_id: row
        for row in evidence
        for finding_id in row["finding_ids"]
    }
    panel_by_finding = {
        finding_id: panel
        for panel in review["panels"]
        for finding_id in panel["finding_ids"]
    }
    checks = []
    represented = set()
    for stage in analysis["stages"]:
        methods = CHECK_METHODS.get(stage["name"], {stage["name"]})
        linked = [finding for finding in findings if finding["method_id"] in methods]
        finding_ids = [finding["finding_id"] for finding in linked]
        represented.update(finding_ids)
        if stage["status"] == "COMPLETED" and not finding_ids:
            raise ValueError("COMPLETED_READER_CHECK_WITHOUT_FINDING")

        result = INCOMPLETE_CHECK_RESULTS.get(stage["status"])
        references = set()
        if linked:
            results = []
            for finding in linked:
                row = evidence_by_finding.get(finding["finding_id"])
                panel = panel_by_finding.get(finding["finding_id"], {})
                if row:
                    results.append(row["status"] + ". " + row["interpretation"])
                    references.update(row["reference_ids"])
                elif panel.get("meaning"):
                    results.append(panel["meaning"])
                else:
                    results.append(finding["summary"])
                references.update(panel.get("reference_ids", []))
            result = " ".join(results)
            if not references:
                raise ValueError("COMPLETED_READER_CHECK_WITHOUT_REFERENCE")
        elif result is None:
            result = "No completed finding was saved for this check."

        checks.append(
            {
                "check_key": stage["name"],
                "title": (
                    "Soko-786 AI detector"
                    if policy in ("investigation-reader-v8", "investigation-reader-v9") and stage["name"] == "cf224"
                    else CHECK_TITLES.get(stage["name"], stage["name"].replace("_", " ").capitalize())
                ),
                "status": stage["status"],
                "result": result,
                "reason_code": stage.get("reason_code"),
                "finding_ids": finding_ids,
                "reference_ids": sorted(references),
            }
        )
    if represented != set(finding_by_id):
        raise ValueError("UNMAPPED_READER_FINDING")
    return checks


def build_document(snapshot):
    from services.worker.reporting.reader import measurement_cards

    analysis = snapshot["analysis"]
    policy = snapshot.get("reader_policy", "investigation-reader-v1")
    visual = policy == "investigation-reader-v10"
    if visual:
        # Reuse the frozen v9 measurement and technical appendix catalog.
        policy = "investigation-reader-v9"
    revised = policy in (
        "investigation-reader-v2", "investigation-reader-v3", "investigation-reader-v4",
        "investigation-reader-v5", "investigation-reader-v6", "investigation-reader-v7",
        "investigation-reader-v8", "investigation-reader-v9",
    )
    current = policy == "investigation-reader-v6"
    detector_v2 = policy in ("investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9")
    review = snapshot["review"]
    validate_links(
        analysis, review, require_references=True,
        require_finding_identity=snapshot.get("schema_version") in ("report-v10", "report-v11", "report-v12", "report-v13", "report-v14"),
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
        "AI_GENERATION_LIKELY": "Likely AI-generated",
        "AI_SIGNAL_REVIEW": "Possibly AI-generated",
        "EVIDENCE_CONFLICT": "Conflicting evidence",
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
        show_crop = policy not in ("investigation-reader-v4", "investigation-reader-v5", "investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9") or "MODEL_ORIGIN_SIGNAL" in by_claim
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
        "dinov3": "Secondary AI detector",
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
    if policy in ("investigation-reader-v4", "investigation-reader-v5", "investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9"):
        for row in evidence:
            if row["evidence_key"] == "editable-tags" and row["status"] == "0 selected fields":
                row["status"] = "No selected tags found"
    detector_status = None
    secondary_detector_status = None
    decision_policy = None
    if policy in ("investigation-reader-v5", "investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9"):
        if current:
            decision_policy = (
                "A trusted signed record decides first. Otherwise generator recipes or names in the file's metadata, "
                "or a strong AI detector response (0.60 or above), mark the image Likely AI-generated. A weaker response "
                "(0.40 to 0.60) asks for review. A low score never counts as proof of a camera photo."
            )
        elif policy == "investigation-reader-v9":
            decision_policy = (
                "A valid signed AI declaration is handled first; signer trust is shown separately. A trusted signed "
                "camera record is checked against other AI clues. Otherwise, generator traces or an editable AI label "
                "may support Likely AI-generated. Soko-786 (primary; unchanged OwensLab commfor-224) and DINOv3-L LoRA "
                "(secondary; team-trained 5-crop ViT-L) are evaluated independently without summing scores. A strong "
                "Soko-786 response (0.85 or above) or corroborated elevated response may support Likely AI-generated; "
                "secondary-only or moderate responses route to review. These development bands are not probabilities. "
                "A low score never proves camera origin."
            )
        elif policy == "investigation-reader-v8":
            decision_policy = (
                "A valid signed AI declaration is handled first; signer trust is shown separately. A trusted signed "
                "camera record is checked against other AI clues. Otherwise, generator traces or an editable AI label "
                "may support Likely AI-generated. A strong Soko-786 response (0.85 or above) may also support that result. "
                "Soko-786 is the app display name for the unchanged OwensLab commfor-224 classifier; no separately "
                "trained Soko-786 checkpoint is installed. From 0.60, the outcome depends on camera-style tags and "
                "repeat views; some responses from 0.40 may prompt review. These development bands are not probabilities. "
                "A low score never proves camera origin."
            )
        elif policy == "investigation-reader-v7":
            decision_policy = (
                "A valid signed AI declaration is handled first; signer trust is shown separately. A trusted signed "
                "camera record is checked against other AI clues. Otherwise, generator traces or an editable AI label "
                "may support Likely AI-generated. A strong CF-224 response (0.85 or above) may also support that result. "
                "From 0.60, the outcome depends on camera-style tags and repeat views; some responses from 0.40 may prompt "
                "review. These development bands are not probabilities. A low score never proves camera origin."
            )
        else:
            decision_policy = (
                "AI detected requires a verified record from a trusted signer that explicitly declares AI creation. "
                "Conflicting or insufficient source evidence leaves the verdict Unclear. The model and image checks provide context."
            )
        traces = by_claim.get("GENERATOR_TRACE")
        if detector_v2 and traces:
            labels = sorted({t["label"] for t in traces["value"].get("traces", [])})
            found = traces["value"].get("generation_traces", 0) > 0
            add_evidence(
                "generator-traces",
                "AI generator traces",
                "Generator traces found" if found else "AI editing label found" if labels else "No generator traces found",
                "red" if found else "amber" if labels else "neutral",
                ("Found: " + "; ".join(labels) + ".") if labels else "No generation recipe, generator name or AI label was found in the metadata.",
                "Camera capture does not write these entries, so they weigh strongly towards AI use."
                if labels else "Sharing and re-export usually remove these entries, so their absence says little.",
                "Metadata can be copied onto a camera photo or removed from a generated image.",
                traces,
                ["R4", "R7"],
            )
        detector_stage = next((s for s in analysis["stages"] if s["name"] == "cf224"), {})
        signals = [f for f in findings if f["claim_type"] == "MODEL_ORIGIN_SIGNAL"]
        signal = next((f for f in signals if f.get("method_id") != "dinov3l-lora"), None)
        secondary_signal = next((f for f in signals if f.get("method_id") == "dinov3l-lora"), None)
        if signal:
            if detector_stage.get("status") != "COMPLETED":
                raise ValueError("REPORT_DETECTOR_STAGE_MISMATCH")
            score = signal["value"]["sigmoid_score"]
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
                raise ValueError("REPORT_DETECTOR_RESPONSE_INVALID")
            band = decision.get("detector_band") if detector_v2 else None
            detector_status = {
                "STRONG": "Strong AI response", "ELEVATED": "Elevated AI response",
                "WEAK": "Weak AI response", "LOW": "Low AI response",
            }.get(band, "Experimental response recorded")
            add_evidence(
                "detector",
                "Soko-786 AI detector" if policy in ("investigation-reader-v8", "investigation-reader-v9") else "AI detector",
                f"Model response {score:.6g} on a 0–1 scale",
                "red" if band in ("STRONG", "ELEVATED") else "amber" if band == "WEAK" else "neutral",
                (
                    "Soko-786 is the app display name for the unchanged OwensLab commfor-224 classifier. "
                    "Its higher responses indicate a stronger AI-generation signal; no separately trained Soko-786 "
                    "checkpoint is installed."
                    if policy in ("investigation-reader-v8", "investigation-reader-v9")
                    else "CF-224 measured the uploaded image. Higher responses indicate a stronger AI-generation signal from the model."
                ),
                {
                    "STRONG": "This response is in the strong band (0.85 or above). Camera images rarely reached it in development tests.",
                    "ELEVATED": "This response is in the elevated band (0.60 to 0.85). Camera images rarely reached it in development tests.",
                    "WEAK": "This response is in the weak band (0.40 to 0.60). It asks for review but does not flag the image alone.",
                    "LOW": "A low response does not prove a camera photo. The detector misses many generated images.",
                }.get(band, "This score has no validated cutoff for deciding the origin of this image."),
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
        if policy == "investigation-reader-v9":
            sec_stage = next((s for s in analysis["stages"] if s["name"] == "dinov3"), {})
            if secondary_signal:
                if sec_stage.get("status") != "COMPLETED":
                    raise ValueError("REPORT_DETECTOR_STAGE_MISMATCH")
                sec_score = secondary_signal["value"]["sigmoid_score"]
                if isinstance(sec_score, bool) or not isinstance(sec_score, (int, float)) or not 0 <= sec_score <= 1:
                    raise ValueError("REPORT_DETECTOR_RESPONSE_INVALID")
                sec_band = decision.get("secondary_detector_band")
                secondary_detector_status = {
                    "STRONG": "Strong AI response", "ELEVATED": "Elevated AI response",
                    "WEAK": "Weak AI response", "LOW": "Low AI response",
                }.get(sec_band, "Experimental response recorded")
                add_evidence(
                    "secondary-detector",
                    "DINOv3-L LoRA AI detector",
                    f"Model response {sec_score:.6g} on a 0–1 scale",
                    (
                        "red"
                        if sec_band in ("STRONG", "ELEVATED") and decision["code"] == "AI_GENERATION_LIKELY"
                        else "amber"
                        if sec_band in ("STRONG", "ELEVATED", "WEAK")
                        else "neutral"
                    ),
                    "DINOv3-L LoRA is the team-trained secondary detector evaluated across 5 aligned native 256 px crops (step 4,687 EMA weights).",
                    {
                        "STRONG": "This secondary response is in the strong band (0.85 or above); corroborate with Soko-786 and source history.",
                        "ELEVATED": "This secondary response is in the elevated band (0.60 to 0.85); corroborate with Soko-786 and source history.",
                        "WEAK": "This secondary response is in the weak band (0.40 to 0.60), near the NB-9 1% R-cal triage region; review recommended.",
                        "LOW": "A low secondary response does not prove a camera photo; detectors miss many generated images.",
                    }.get(sec_band, "This secondary score has no validated cutoff for deciding origin."),
                    "NB-9 evaluation observed 15.2%/5.8% T3 false-positive rates at nominal 5%/1% targets; blur and compression can shift scores.",
                    secondary_signal,
                    ["R8", "R17"],
                )
            else:
                secondary_detector_status = {
                    "UNSUPPORTED": "Unavailable for this inspection",
                    "ERROR": "Check failed",
                    "CANCELLED": "Check cancelled",
                    "NOT_APPLICABLE": "Check does not apply",
                }.get(sec_stage.get("status"), "No completed model result")
        format_findings(evidence, by_claim)
    checks = (
        build_checks(analysis, evidence, review, policy)
        if policy in ("investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9")
        else []
    )
    used = {
        r
        for item in evidence + exhibits + measured + checks
        for r in item["reference_ids"]
    }
    document = ReaderDocument.model_validate(
        {
            "policy": policy,
            "detector_status": detector_status,
            "secondary_detector_status": secondary_detector_status,
            "decision_policy": decision_policy,
            "title": title,
            "explanation": explanation,
            "tone": "amber" if decision["code"] == "INCONCLUSIVE" else tone,
            "trust": trust,
            "next_step": next_step,
            "evidence": evidence,
            "exhibits": exhibits,
            "checks": checks,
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
    if visual:
        from .origin_reading import build_reading

        document.policy = "investigation-reader-v10"
        document.reading = build_reading(document, analysis, decision)
        document.decision_policy = document.decision_policy.replace(
            "unchanged OwensLab commfor-224)", "unchanged OwensLab commfor-224 classifier)"
        )
    validate_document(document, analysis)
    return document


def validate_document(document, analysis):
    ids = {f["finding_id"] for f in analysis["findings"]}
    refs = {r.reference_id for r in document.references}
    for item in document.evidence + document.exhibits + document.measurements:
        if not item.finding_ids or not set(item.finding_ids) <= ids or not item.reference_ids or not set(item.reference_ids) <= refs:
            raise ValueError("UNRESOLVED_READER_EVIDENCE")
    for check in document.checks:
        if not set(check.finding_ids) <= ids or not set(check.reference_ids) <= refs:
            raise ValueError("UNRESOLVED_READER_CHECK")
    if document.policy in ("investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9", "investigation-reader-v10") and len(document.checks) != len(analysis["stages"]):
        raise ValueError("INCOMPLETE_READER_CHECKS")
    if any(check.status == "COMPLETED" and not check.finding_ids for check in document.checks):
        raise ValueError("COMPLETED_READER_CHECK_WITHOUT_FINDING")
    if any(e.tone == "red" for e in document.evidence):
        decision = (
            analysis["assessment"].get("verdict")
            or verdict(analysis["findings"], analysis["status"]).model_dump()
        )
        allowed = (
            ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED", "AI_GENERATION_LIKELY")
            if document.policy
            in ("investigation-reader-v6", "investigation-reader-v7", "investigation-reader-v8", "investigation-reader-v9", "investigation-reader-v10")
            else ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED")
        )
        if decision["code"] not in allowed:
            raise ValueError("INVALID_READER_ORIGIN_FLAG")


def snapshot_document(snapshot):
    document = ReaderDocument.model_validate(snapshot["reader_document"])
    validate_document(document, snapshot["analysis"])
    if document != build_document(snapshot):
        raise ValueError("READER_DOCUMENT_MISMATCH")
    return document
