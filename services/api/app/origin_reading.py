"""Freeze a three-part reading of completed findings without changing the verdict."""

from .contracts import OriginObservation, OriginReading, SamplingMap
from .verdict import source_term


def build_reading(document, analysis, decision):
    checks = document.checks
    completed = {fid for check in checks if check.status == "COMPLETED" for fid in check.finding_ids}
    findings = {f["finding_id"]: f["value"] for f in analysis["findings"]}
    rows = {row.evidence_key: row for row in document.evidence}
    observations = []

    def value(key):
        return findings[rows[key].finding_ids[0]] if key in rows else {}

    def add(direction, keys, title, observation, meaning, limitation, responses=()):
        if any(not set(rows[key].finding_ids) <= completed for key in keys):
            raise ValueError("INCOMPLETE_ORIGIN_OBSERVATION")
        steps = []
        if not responses:
            steps.append({"label": "File fingerprint", "value": analysis["original_sha256"][:12]})
            if keys == ["source-record"]:
                steps.extend(
                    [
                        {"label": "Signature", "value": "Matches this file"},
                        {
                            "label": "Signer",
                            "value": {
                                "TRUSTED_UNDER_POLICY": "Trusted under policy",
                                "UNTRUSTED": "Not trusted under policy",
                            }.get(record.get("trust"), "Trust unassessed"),
                        },
                        {
                            "label": "Signed claim",
                            "value": "AI creation" if direction == "support" else "Camera capture",
                        },
                    ]
                )
            else:
                steps.extend(
                    [
                        {"label": "Location", "value": "Editable metadata"},
                        {
                            "label": "Entry",
                            "value": "Generator trace" if keys == ["generator-traces"] else "AI creation tag",
                        },
                    ]
                )
        observations.append(
            OriginObservation(
                steps=steps,
                direction=direction,
                evidence_keys=keys,
                title=title,
                observation=observation,
                meaning=meaning,
                limitation=limitation,
                responses=list(responses),
            )
        )

    # Keep the underlying verdict intact when a scoped flag calls for review.
    if decision["code"] not in ("AI_GENERATION_DECLARED", "AI_EDITING_DECLARED", "AI_GENERATION_LIKELY"):
        for row in rows.values():
            if row.tone == "red":
                row.tone = "amber"
    if analysis["status"] in ("FAILED", "CANCELLED"):
        document.title = "Insufficient examination"
    record = value("source-record")
    if record.get("validation") == "VALID":
        terms = {
            source_term(action.get("digitalSourceType"))
            for assertion in record.get("assertions", [])
            for action in assertion.get("actions", [])
        }
        if "trainedAlgorithmicMedia" in terms:
            add(
                "support",
                ["source-record"],
                "Signed record names AI creation",
                "The signature matches this file. " + document.trust + ".",
                "The signer says a generative tool created the image.",
                "The signature protects the statement. It cannot verify every detail of the scene.",
            )
        if (
            terms & {"digitalCapture", "computationalCapture"}
            and record.get("trust") == "TRUSTED_UNDER_POLICY"
        ):
            add(
                "challenge",
                ["source-record"],
                "A trusted signer reports camera capture",
                "The signature matches this file and the signer is trusted under this policy.",
                "The recorded history includes a camera capture, which challenges a fully generated origin.",
                "The image could still contain later edits or generated material.",
            )

    tags = value("editable-tags").get("fields", {})
    if any(
        name.split(":")[-1] == "DigitalSourceType" and source_term(text) == "trainedAlgorithmicMedia"
        for name, text in tags.items()
    ):
        add(
            "support",
            ["editable-tags"],
            "An editable tag names AI creation",
            "The source type says the image was generated.",
            "This label explicitly describes how the image was made.",
            "Anyone can change or copy the label.",
        )
    traces = value("generator-traces")
    # A scanner can rediscover the same IPTC declaration in the credential container.
    # Preserve that check in the appendix without presenting it as corroboration.
    repeated_label = (
        any(item.direction == "support" for item in observations)
        and traces.get("traces")
        and all(trace["kind"] == "AI_SOURCE_LABEL" for trace in traces["traces"])
    )
    if traces.get("generation_traces", 0) > 0 and not repeated_label:
        add(
            "support",
            ["generator-traces"],
            "The file contains generator traces",
            rows["generator-traces"].observation,
            "These entries can be left behind when a generator saves an image.",
            "Someone could copy the entries into another file.",
        )

    detectors = [
        ("detector", "Soko-786", "detector_band"),
        ("secondary-detector", "DINOv3-L LoRA", "secondary_detector_band"),
    ]
    high = []
    for key, name, field in detectors:
        band = decision.get(field)
        if key in rows and band in ("ELEVATED", "STRONG"):
            high.append(key)
            add(
                "support",
                [key],
                name + " flagged a pattern",
                f"The response fell in the {band.lower()} development band.",
                "The detector found patterns it associates with generated images.",
                "Real photos can trigger this response. The scale measures model output, not probability.",
                [value(key)["sigmoid_score"]],
            )
    keys = [key for key, _, _ in detectors]
    if len(high) == 1 and all(key in rows and decision.get(field) for key, _, field in detectors):
        add(
            "challenge",
            keys,
            "The detectors disagree",
            "Only one detector reached an elevated or strong response.",
            "This limits how much the two checks together support AI generation.",
            "A lower response can miss generated images. It cannot establish camera capture.",
            [value(key)["sigmoid_score"] for key in keys],
        )

    count = sum(check.status == "COMPLETED" for check in checks)
    mode = "Deep inspection" if document.deep_requested else "Standard inspection"
    state = analysis["status"].replace("_", " ").capitalize()
    scope = f"{mode} / {state}. {count} of {len(checks)} requested checks completed."
    if count < len(checks):
        scope += " Coverage is limited. Missing checks give no evidence either way."
    sampling = None
    for exhibit in document.exhibits:
        if exhibit.kind == "processing":
            exhibit.caption = (
                "Each bar shows the change from the original detector response after saving a copy. "
                "These are different versions of one image, not independent tests of origin."
            )
        if exhibit.kind != "regions":
            continue
        data = findings[exhibit.finding_ids[0]]
        width, height = data["encoded_width"], data["encoded_height"]
        boxes = []
        for window in data["native_region_diagnostics"]["regions"]:
            box = window["region"]
            if box["x"] + box["width"] > width or box["y"] + box["height"] > height:
                raise ValueError("INVALID_SAMPLING_WINDOW")
            boxes.append(
                {
                    "x": box["x"] / width,
                    "y": box["y"] / height,
                    "width": box["width"] / width,
                    "height": box["height"] / height,
                }
            )
        sampling = SamplingMap(width=width, height=height, boxes=boxes)
        exhibit.caption = (
            "The boxes mark the five measured areas before display rotation. Longer bars mean more "
            "local variation in brightness (RMS levels). Texture and compression can both cause this. "
            "These measurements cannot locate AI edits."
        )
    return OriginReading(scope=scope, observations=observations, sampling=sampling)
