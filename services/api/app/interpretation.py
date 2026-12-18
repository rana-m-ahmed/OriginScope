"""Deterministic, finding-linked interpretations; qualitative weight always names its claim scope."""

from copy import deepcopy

from .references import REFERENCES
from .source_types import generative_declaration
from .verdict import detector_band

POLICY_ID = "human-evidence-review-v3"

BLIND_SPOTS = [
    {
        "method": "Pixel-level manipulation localization",
        "status": "NOT_IMPLEMENTED",
        "reason": "A whole-image origin classifier cannot locate edited pixels.",
    },
    {
        "method": "Camera attribution / PRNU",
        "status": "REFERENCE_REQUIRED",
        "reason": "Needs trusted images from the same physical camera and a validated comparison protocol.",
    },
    {
        "method": "Independent second detector / own trained ViT",
        "status": "NOT_QUALIFIED",
        "reason": "No second validated checkpoint or team-trained artifact is available. Same-model transformations are not independent votes.",
    },
    {
        "method": "Reverse-source and publication-history search",
        "status": "NOT_REQUESTED",
        "reason": "Private images are not sent to external search services without explicit consent.",
    },
    {
        "method": "Issuer-specific watermark verification",
        "status": "NOT_IMPLEMENTED",
        "reason": "Requires a supported issuer and verification method; missing watermark is not evidence of AI origin.",
    },
    {
        "method": "Visual content, shadows, anatomy and text plausibility",
        "status": "HUMAN_REVIEW_REQUIRED",
        "reason": "No validated visual-reasoning or geometry analyzer ran. Unusual content alone cannot attribute generation.",
    },
    {
        "method": "CFA or camera-model attribution",
        "status": "NOT_QUALIFIED",
        "reason": "A tested camera pipeline and reference evaluation are required.",
    },
    {
        "method": "Universal real/fake probability",
        "status": "UNSUPPORTED_CLAIM",
        "reason": "No calibrated, source-matched origin probability or universal error rate is established.",
    },
    {
        "method": "ELA / noise / frequency / double-compression attribution",
        "status": "NOT_QUALIFIED",
        "reason": "Bounded residual, grid and re-encode measurements may describe processing where requested; they are not PRNU, double-compression attribution or a validated origin rule.",
    },
]


# Same-model responses and overlapping JPEG observations share explicit mechanism groups.
EVIDENCE_GROUPS = (
    ("File custody", ("PROVENANCE_INTEGRITY",), ("BYTE_INTEGRITY",)),
    ("Signed declarations", ("PROVENANCE_INTEGRITY", "CONTENT_ORIGIN", "ACQUISITION_PATH", "MODIFICATION_HISTORY"),
     ("PROVENANCE_PRESENCE",)),
    ("Editable metadata", ("ACQUISITION_PATH", "MODIFICATION_HISTORY"), ("METADATA_DECLARED",)),
    ("Generator traces in metadata", ("CONTENT_ORIGIN", "ACQUISITION_PATH"), ("GENERATOR_TRACE",)),
    ("Encoding and pixel structure", ("MODIFICATION_HISTORY",), ("FILE_STRUCTURAL", "JPEG_COEFFICIENT_CONTEXT")),
    ("Geometric correspondence", ("MODIFICATION_HISTORY",), ("REGION_CORRESPONDENCE",)),
    ("Soko-786 and its repeated views", ("CONTENT_ORIGIN",), ("MODEL_ORIGIN_SIGNAL", "PROCESSING_SENSITIVITY")),
)


def evidence_groups(findings):
    groups = []
    for mechanism, dimensions, claims in EVIDENCE_GROUPS:
        ids = [f["finding_id"] for f in findings if f["claim_type"] in claims]
        if ids:
            has_dinov3 = any(f.get("method_id") == "dinov3l-lora" for f in findings if f["finding_id"] in ids)
            label = "Paired AI detectors (Soko-786 & DINOv3-L LoRA) and repeated views" if (
                mechanism == "Soko-786 and its repeated views" and has_dinov3
            ) else mechanism
            groups.append({"mechanism": label, "dimensions": list(dimensions), "finding_ids": ids})
    return groups


def review(findings: list[dict], stages: list[dict]) -> dict:
    panels = []
    for index, f in enumerate(findings, 1):
        value, kind = f["value"], f["claim_type"]
        common = {
            "finding_ids": [f["finding_id"]],
            "label": f"F{index}",
            "observation": f["summary"],
            "reference_ids": [],
            "weight": "CONTEXT_ONLY",
            "origin_relevance": "NO_ORIGIN_CONCLUSION",
        }
        if kind == "BYTE_INTEGRITY":
            panel = {
                "title": "Original-file integrity",
                "reference_ids": ["R13"],
                "weight": "STRONG_WITHIN_SCOPE",
                "scope": "Identity of bytes since upload, not capture history",
                "meaning": "The stored bytes agree with the SHA-256 receipt taken at intake. This supports the application's handling of this file.",
                "alternative_view": "An AI-generated image and a camera photo can both have perfectly preserved hashes.",
                "example": "Hypothetical example: a generated portrait uploaded without alteration passes this check just like a camera JPEG.",
                "next_step": "Use this digest when comparing the supplied original with exported receipts or later copies.",
            }
        elif kind == "METADATA_DECLARED":
            count = len(value.get("fields", {}))
            panel = {
                "title": "Editable camera and software declarations",
                "scope": "What selected metadata fields declare",
                "reference_ids": ["R4"],
                "meaning": f"The parser returned {count} allowlisted metadata fields. A make/model/date/software tag is a declaration, not independently verified capture history.",
                "alternative_view": "A genuine photo may lose metadata during sharing. A generated or edited image may carry copied camera tags.",
                "example": "Hypothetical example: a messaging app removes camera tags from a genuine photograph; their absence does not make it synthetic.",
                "next_step": "If capture provenance matters, obtain the consented original/RAW file and compare a documented source history.",
            }
            declarations = [
                generative_declaration(str(v))
                for k, v in value.get("fields", {}).items()
                if k.split(":")[-1] == "DigitalSourceType"
            ]
            if count := len(value.get("consistency", [])):
                panel["meaning"] += f" {count} declared dimension values differ from the decoded size."
            if declared := [v for v in declarations if v]:
                panel["meaning"] += (
                    " The editable digital-source-type declaration states: "
                    + "; ".join(declared)
                    + ". That declaration has not been independently verified."
                )
                panel["origin_relevance"] = "EDITABLE_GENERATIVE_DECLARATION"
                panel["reference_ids"].append("R7")
        elif kind == "PROVENANCE_PRESENCE":
            presence, validation, trust = value.get("presence"), value.get("validation"), value.get("trust")
            generative = any(
                generative_declaration(str(action.get("digitalSourceType", "")))
                for assertion in value.get("assertions", [])
                for action in assertion.get("actions", [])
            )
            if presence == "ABSENT":
                meaning = "The supported Content Credentials scan found no manifest. This is a neutral result for AI origin."
            elif validation == "VALID":
                meaning = f"The active claim's signature and content binding validate. Signer trust is {trust.lower().replace('_', ' ')} under the recorded local policy."
                if generative:
                    meaning += " Its signed action data declares a trained-algorithmic-media source type. This is a signed assertion, not a claim that every pixel is synthetic."
            elif validation == "INVALID":
                meaning = "Credential validation reported a mismatch or invalid claim. This concerns the credential/content relationship; it does not identify AI generation."
            else:
                meaning = "Credential presence or validity could not be fully assessed. An unavailable scan is not equivalent to absent credentials."
            if (value.get("checks") or {}).get("action_coverage") == "INCOMPLETE":
                meaning += " Only part of the signed action history could be interpreted."
            panel = {
                "title": "Signed provenance and declared history",
                "scope": "Signed claims and trust under a named policy",
                "reference_ids": ["R1", "R7"],
                "weight": "STRONG_WITHIN_SCOPE"
                if validation == "VALID" and trust == "TRUSTED_UNDER_POLICY"
                else "QUALIFIED_ASSERTION"
                if validation == "VALID"
                else "CONTEXT_ONLY",
                "origin_relevance": "SIGNED_GENERATIVE_ASSERTION"
                if generative and validation == "VALID"
                else "NO_ORIGIN_CONCLUSION",
                "meaning": meaning,
                "alternative_view": "A signature can accurately record editing or generation history without establishing that a pictured event happened. An untrusted signer may still have a valid signature.",
                "example": "Hypothetical example: a valid signed claim records AI-assisted retouching of a camera photograph; this does not imply the complete scene was generated.",
                "next_step": "Review the signed actions and signer policy, then corroborate important historical claims with source material.",
            }
        elif kind == "JPEG_COEFFICIENT_CONTEXT":
            panel = {
                "title": "JPEG coefficient research",
                "scope": "Encoded luma blocks and aligned and shifted-grid research probes",
                "weight": "EXPERIMENTAL_DIAGNOSTIC",
                "reference_ids": ["R5", "R15"],
                "meaning": f"Measured coefficients in {len(value['regions'])} encoded regions. The ideal gap counts and shifted-grid distances describe separate compression hypotheses.",
                "alternative_view": "Scene content, low sample counts, clipping and ordinary exports can produce similar distributions.",
                "example": "Hypothetical example: a photograph saved twice can carry quantization traces with no change to the scene.",
                "next_step": "Compare known processing histories. The measurements do not establish the number of prior saves.",
            }
        elif kind == "REGION_CORRESPONDENCE":
            count = len(value["region_pairs"])
            panel = {
                "title": "Geometric correspondence research",
                "scope": "Same-image feature correspondence in original encoded coordinates",
                "weight": "EXPERIMENTAL_DIAGNOSTIC",
                "reference_ids": ["R16"],
                "meaning": (
                    f"Candidate region pairs with geometric support: {count}."
                    if count else "This run did not yield a supported region pair. Small or smooth regions may be missed."
                ),
                "alternative_view": "Natural repetition or multiple similar objects can produce coherent correspondences.",
                "example": "Hypothetical example: repeated windows on a building can match one another.",
                "next_step": "Compare the paired regions against the earliest available copy. The method does not identify which region came first.",
            }
        elif kind == "GENERATOR_TRACE":
            traces = value.get("traces", [])
            labels = sorted({t["label"] for t in traces})
            panel = {
                "title": "AI generator traces in metadata",
                "weight": "STRONG_EDITABLE_DECLARATION" if value.get("generation_traces") else "CONTEXT_ONLY",
                "scope": "Metadata containers of this file; pixel data is not searched",
                "reference_ids": ["R4", "R7"],
                "origin_relevance": "EDITABLE_GENERATIVE_DECLARATION" if traces else "NO_ORIGIN_CONCLUSION",
                "meaning": (
                    "The file carries: " + "; ".join(labels) + ". Camera capture does not write generation recipes "
                    "or generator names, so these traces weigh strongly towards AI generation or editing."
                    if traces else
                    "No generation recipe, generator name or AI-source label was found. Sharing and re-export "
                    "usually strip these entries, so their absence says little."
                ),
                "alternative_view": "Metadata can be copied onto a camera photo or removed from a generated image.",
                "example": "Hypothetical example: a generated PNG keeps its prompt and seed until it is uploaded to a social network.",
                "next_step": "Ask the provider for the original export and the generator account or project it came from.",
            }
        elif kind == "MODEL_ORIGIN_SIGNAL":
            band = detector_band(value.get("sigmoid_score"))
            if f.get("method_id") == "dinov3l-lora":
                panel = {
                    "title": "DINOv3-L LoRA statistical response",
                    "weight": "EXPERIMENTAL_SIGNAL",
                    "scope": "Secondary team-trained ViT-L LoRA detector on 5 aligned native 256 px crops",
                    "reference_ids": ["R2", "R3", "R8", "R9", "R17"],
                    "origin_relevance": "UNCLASSIFIED_MODEL_RESPONSE",
                    "meaning": f"Raw logit {value.get('raw_logit')}; sigmoid score {value.get('sigmoid_score')}. Higher values are more synthetic-like for the team-trained DINOv3-L LoRA classifier (step 4,687 EMA weights). Operating band: {(band or 'unavailable').lower()} (strong at 0.85 or above, elevated from 0.60, weak from 0.40). NB-9 measured strong ranking (T2 AUC 0.9874, T3 AUC 0.9739), while observed T3 false-positive rates were 15.2% / 5.8% at nominal 5% / 1% R-cal targets; not a calibrated probability.",
                    "alternative_view": "Blur, recompression, resizing and unseen capture pipelines shift scores and produced false positives in condition-matched subsets.",
                    "example": "Hypothetical example: a camera photograph subjected to heavy sharpening or social-media blur receives a higher response without any AI generation.",
                    "next_step": "Read this alongside the primary Soko-786 detector, signed provenance and source history rather than treating it as a standalone decision.",
                }
            else:
                panel = {
                    "title": "Soko-786 statistical response",
                    "weight": "EXPERIMENTAL_SIGNAL",
                    "scope": "This checkpoint's response to this input and processor",
                    "reference_ids": ["R2", "R3", "R6", "R8", "R9"],
                    "origin_relevance": "UNCLASSIFIED_MODEL_RESPONSE",
                    "meaning": f"Raw logit {value.get('raw_logit')}; sigmoid score {value.get('sigmoid_score')}. Higher values are more synthetic-like for the unchanged OwensLab commfor-224 classifier, shown in the app as Soko-786. Operating band: {(band or 'unavailable').lower()} (strong at 0.85 or above, elevated from 0.60, weak from 0.40). Bands come from a development stress test, where camera copies rarely reached 0.60; the score is not a calibrated probability that the image is AI generated.",
                    "alternative_view": "Unseen generators, JPEG compression and resizing often lower the score of generated images, so a low score does not indicate a camera photo. Added noise produced the few camera false alarms observed in development.",
                    "example": "Hypothetical example: a genuine image is resized and recompressed before upload; a model response to that processing is not proof of synthetic origin.",
                    "next_step": "Use source-matched, rights-cleared calibration and independent evaluation before applying an operational threshold; inspect processing sensitivity when requested.",
                }
        elif kind == "PROCESSING_SENSITIVITY":
            panel = {
                "title": "Sensitivity to controlled processing",
                "weight": "EXPERIMENTAL_DIAGNOSTIC",
                "scope": "Same model, one original, repeated transformed views",
                "reference_ids": ["R2", "R5", "R6", "R8", "R9"],
                "meaning": "The model was rerun on explicitly derived JPEG/resized copies. The table shows how its continuous output changes; transformed copies are repeated measurements of one image.",
                "alternative_view": "Sensitivity can occur for both generated and camera images. Stable output also cannot establish authenticity, and these views are not independent detector votes.",
                "example": "Hypothetical example: a social-media JPEG conversion shifts the model score without changing what the scene depicts.",
                "next_step": "Compare response changes with the intended deployment's normal processing, using independently labeled image groups.",
            }
        else:
            panel = {
                "title": "File and image-processing observations",
                "scope": "Observable file structure and bounded raster statistics",
                "reference_ids": ["R5"],
                "meaning": "Format, dimensions, color encoding, JPEG tables and bounded image statistics describe this file's representation. These checks have no validated AI-origin threshold.",
                "alternative_view": "Camera images and generated images can share the same codec, dimensions, sharpness, noise and compression settings.",
                "example": "Hypothetical example: exporting both a camera photo and a generated picture through the same editor gives both similar JPEG tables.",
                "next_step": "Treat these as context and reproducibility data. Do not turn quality/compression observations into an origin verdict.",
            }
            if f["method_id"] == "container":
                panel["title"] = "Container and dimensions at intake"
                panel["meaning"] = (
                    f"The intake receipt records {value.get('media_type')} with encoded dimensions {value.get('width')} x {value.get('height')}. These describe the accepted representation, not its origin."
                )
        panels.append({**common, **panel})
        if (
            spatial := value.get("spatial_diagnostics")
            if f["method_id"] == "bounded-raster-diagnostics"
            else None
        ):
            panels.append(
                {
                    **common,
                    "label": common["label"] + " / pixels",
                    "title": "Native pixel and processing context",
                    "scope": "One bounded native center region, not the entire picture",
                    "reference_ids": ["R5", "R8", "R10"],
                    "meaning": (
                        f"A native {spatial['region']['width']} x {spatial['region']['height']} pixel region was measured without resizing. Residual RMS is {spatial.get('residual_rms')}; it describes local pixel detail, not a physical sensor fingerprint. Grid differences and deliberate JPEG re-encoding error remain descriptive."
                        if spatial["status"] == "COMPLETED"
                        else "The native region is too small for the pixel-context recipe; no measurements or clean result were substituted."
                    ),
                    "alternative_view": "Edges, fabrics, sharpening, denoising and compression change these measurements in both camera and generated images. A visually smooth area is not evidence that camera noise is absent.",
                    "example": "Hypothetical example: a photographed brick wall has repeating edges that raise an eight-pixel grid statistic without any AI involvement.",
                    "next_step": "Request an earlier original and documented processing history. Camera attribution additionally requires trusted same-device reference images and a validated matching protocol.",
                }
            )
    covered = {stage["name"] for stage in stages if stage["status"] == "COMPLETED"}
    missing = [
        {"method": s["name"], "status": s["status"], "reason": s.get("reason_code") or "No completed finding"}
        for s in stages
        if s["status"] != "COMPLETED"
    ]
    signed = [p for p in panels if p["origin_relevance"] == "SIGNED_GENERATIVE_ASSERTION"]
    declared = [p for p in panels if p["origin_relevance"] == "EDITABLE_GENERATIVE_DECLARATION"]
    conclusion = (
        "A credential with valid signature/content binding declares generative media. Signer trust is reported separately; this qualified assertion does not verify all pixels or scene truth."
        if signed
        else "Editable metadata declares generative AI creation or editing. That declaration is unverified; the available checks do not independently establish image origin."
        if declared
        else "The available checks do not establish whether this image is AI generated or camera captured. Review the separate evidence channels and their limitations."
    )
    blind_spots = [
        spot
        for spot in deepcopy(BLIND_SPOTS)
        if not (
            spot["method"] == "Independent second detector / own trained ViT"
            and "dinov3" in covered
        )
    ]
    return {
        "policy_id": POLICY_ID,
        "headline": "Image origin is not conclusively established",
        "conclusion": conclusion,
        "conclusion_finding_ids": [f for p in signed + declared for f in p["finding_ids"]],
        "weighting_rule": "Qualitative weights apply only to each stated claim scope. No cross-channel sum, vote or authenticity probability is calculated.",
        "completed_methods": len(covered),
        "requested_methods": len(stages),
        "panels": panels,
        "coverage_gaps": missing + blind_spots,
        "review_questions": [
            "Can the provider supply a consented original/RAW file or a documented earlier copy?",
            "Do signed actions, editable declarations and source records describe compatible histories?",
            "Was the image resized, recompressed, screenshotted or exported before upload?",
            "Does an independently evaluated detector cover this camera/generator/source domain?",
        ],
        "references": deepcopy(REFERENCES),
        "example_scope": "Every example is hypothetical educational context, not an observed event in this image.",
    }
