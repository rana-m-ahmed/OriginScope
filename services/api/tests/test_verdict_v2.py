import math

import pytest

from services.api.app.origin_summary import summarize_origin
from services.api.app.verdict import POLICY_ID, detector_band, verdict

from .test_interpretation import finding
from .test_verdict import PREFIX, declaration

CAMERA_TAGS = {"IFD0:Make": "Canon", "IFD0:Model": "EOS R5", "ExifIFD:ExposureTime": "0.004"}


def score(value, identifier="score"):
    return finding("MODEL_ORIGIN_SIGNAL", {"sigmoid_score": value, "raw_logit": 0.0}, identifier=identifier)


def tags(fields, identifier="metadata"):
    return finding("METADATA_DECLARED", {"fields": fields}, identifier=identifier)


def traces(generation=0, editing=0, recipe=False, identifier="traces"):
    return finding(
        "GENERATOR_TRACE",
        {
            "generation_traces": generation,
            "editing_traces": editing,
            "structured_recipe": recipe,
            "traces": [{"kind": "GENERATOR_NAME", "rule": "midjourney", "label": "Named AI image generator in metadata",
                        "location": "PNG tEXt:Software"}] * (generation + editing),
        },
        identifier=identifier,
    )


def stability(scores):
    return finding("PROCESSING_SENSITIVITY", {"rows": [{"sigmoid_score": s} for s in scores]}, identifier="views")


def summary(items, status="COMPLETED"):
    return summarize_origin(items, status, verdict(items, status).model_dump())


@pytest.mark.parametrize(
    "value,band",
    [(0.0, "LOW"), (0.399, "LOW"), (0.4, "WEAK"), (0.599, "WEAK"), (0.6, "ELEVATED"), (0.7, "ELEVATED"),
     (0.849, "ELEVATED"), (0.85, "STRONG"), (1.0, "STRONG"), (-0.1, None), (1.1, None), (math.nan, None),
     (True, None), ("0.9", None), (None, None)],
)
def test_detector_bands_reject_invalid_scores(value, band):
    assert detector_band(value) == band


@pytest.mark.parametrize("value", [0.6, 0.7, 0.85, 0.99])
def test_elevated_or_strong_detector_flags_likely_ai(value):
    result = verdict([score(value), tags({})])
    assert result.policy_id == POLICY_ID
    assert result.code == "AI_GENERATION_LIKELY" and result.color == "RED"
    assert result.finding_ids == ["score"]
    assert result.model_decision == "DEVELOPMENT_OPERATING_POINT"
    assert f"{value:.2f}" in result.explanation
    assert "not calibrated probabilities" in result.limitations[0]
    headline = summary([score(value)])
    assert headline.state == "LIKELY_AI_GENERATED" and headline.title == "Likely AI-generated"
    assert headline.finding_ids == ["score"]


def test_weak_detector_requests_review_and_low_never_implies_camera():
    weak = verdict([score(0.45)])
    assert weak.code == "AI_SIGNAL_REVIEW" and weak.color == "AMBER"
    assert summary([score(0.45)]).state == "POSSIBLY_AI_GENERATED"
    low = verdict([score(0.05)])
    assert low.code == "INCONCLUSIVE" and low.color == "AMBER"
    assert "does not prove camera capture" in low.explanation
    assert low.finding_ids == ["score"] and low.model_decision == "NOT_CALIBRATED"
    assert summary([score(0.05)]).state == "UNSURE"


def test_camera_style_tags_temper_elevated_response_unless_it_persists():
    camera = tags(CAMERA_TAGS)
    assert verdict([score(0.7), camera]).code == "AI_SIGNAL_REVIEW"
    assert verdict([score(0.9), camera]).code == "AI_GENERATION_LIKELY"
    assert verdict([score(0.5), camera]).code == "INCONCLUSIVE"
    persistent = verdict([score(0.7), camera, stability([0.8, 0.7, 0.6, 0.3])])
    assert persistent.code == "AI_GENERATION_LIKELY"
    assert persistent.finding_ids == ["score", "views"]
    fragile = verdict([score(0.7), camera, stability([0.8, 0.2, 0.1, 0.3])])
    assert fragile.code == "AI_SIGNAL_REVIEW"
    # Make/Model without any exposure setting is not a camera-style declaration.
    assert verdict([score(0.7), tags({"IFD0:Make": "Canon", "IFD0:Model": "X"})]).code == "AI_GENERATION_LIKELY"


def test_generator_traces_flag_even_with_low_or_missing_detector_score():
    for items in ([traces(1)], [traces(1), score(0.02)], [traces(1, recipe=True), score(0.9)]):
        result = verdict(items)
        assert result.code == "AI_GENERATION_LIKELY" and result.color == "RED"
        assert "traces" in result.finding_ids
    assert "score" not in verdict([traces(1), score(0.02)]).finding_ids
    assert "score" in verdict([traces(1), score(0.9)]).finding_ids
    assert "generation recipe" in verdict([traces(1, recipe=True)]).explanation
    assert verdict([traces(0)]).code == "INCONCLUSIVE"


def test_editable_iptc_generation_tag_flags_but_ai_editing_stays_unverified():
    generated = tags({"XMP:DigitalSourceType": PREFIX + "trainedAlgorithmicMedia"})
    assert verdict([generated]).code == "AI_GENERATION_LIKELY"
    edited = tags({"XMP:DigitalSourceType": PREFIX + "compositeWithTrainedAlgorithmicMedia"})
    result = verdict([edited, score(0.1)])
    assert result.code == "AI_USE_UNVERIFIED" and result.finding_ids == ["metadata"]
    assert verdict([traces(editing=1)]).code == "AI_USE_UNVERIFIED"
    # A strong detector response outranks an editing-only label.
    assert verdict([edited, score(0.95)]).code == "AI_GENERATION_LIKELY"
    # Non-vocabulary strings never count.
    assert verdict([tags({"XMP:DigitalSourceType": "trainedAlgorithmicMedia"})]).code == "INCONCLUSIVE"


def test_signed_declarations_still_decide_first():
    created = verdict([declaration("trainedAlgorithmicMedia"), score(0.01)])
    assert created.code == "AI_GENERATION_DECLARED" and created.policy_id == POLICY_ID
    assert verdict([declaration("compositeWithTrainedAlgorithmicMedia"), score(0.99)]).code == "AI_EDITING_DECLARED"
    assert verdict([score(0.99)], "RUNNING").code == "PENDING"


def test_trusted_camera_record_conflicts_with_strong_ai_indicators():
    camera = declaration("digitalCapture", identifier="signed")
    assert verdict([camera, score(0.2)]).code == "CAMERA_CAPTURE_DECLARED"
    assert verdict([camera, score(0.45)]).code == "CAMERA_CAPTURE_DECLARED"
    for indicator in (score(0.7), traces(1), tags({"XMP:DigitalSourceType": PREFIX + "trainedAlgorithmicMedia"})):
        result = verdict([camera, indicator])
        assert result.code == "EVIDENCE_CONFLICT" and result.color == "AMBER"
        assert "signed" in result.finding_ids and indicator["finding_id"] in result.finding_ids
    assert summary([camera, score(0.7)]).state == "CONFLICTING"


def test_untrusted_camera_record_does_not_block_detector_flag():
    untrusted = declaration("digitalCapture", trust="UNTRUSTED")
    assert verdict([untrusted, score(0.75)]).code == "AI_GENERATION_LIKELY"
    low = verdict([untrusted, score(0.1)])
    assert low.code == "INCONCLUSIVE" and "signer is not trusted" in low.explanation
    assert set(low.finding_ids) == {"signed", "score"}


def test_every_flag_links_resolvable_findings():
    for items in ([score(0.9)], [score(0.5)], [traces(1)], [declaration("digitalCapture"), score(0.9)]):
        result = verdict(items)
        assert result.finding_ids and set(result.finding_ids) <= {f["finding_id"] for f in items}
        assert result.reference_ids


def test_valid_signed_ai_declaration_headlines_likely_ai_even_when_signer_untrusted():
    created = declaration("trainedAlgorithmicMedia", trust="UNTRUSTED")
    items = [created, score(0.01), finding("BYTE_INTEGRITY", {}, identifier="integrity")]
    result = verdict(items)
    assert result.code == "AI_GENERATION_DECLARED" and result.detector_band == "LOW"
    headline = summary(items)
    assert headline.state == "LIKELY_AI_GENERATED" and headline.title == "Likely AI-generated"
    assert "not trusted" in headline.explanation
    edited = [declaration("compositeWithTrainedAlgorithmicMedia", trust="UNTRUSTED")]
    assert summary(edited).state == "POSSIBLY_AI_GENERATED"
    # Trusted records keep the original "AI detected" headline.
    trusted = declaration("trainedAlgorithmicMedia")
    trusted["value"]["assertions"][0]["actions"][0]["action"] = "c2pa.created"
    assert summary([trusted, finding("BYTE_INTEGRITY", {}, identifier="integrity")]).title == "AI detected"
    # Invalid signatures never decide.
    assert summary([declaration("trainedAlgorithmicMedia", validation="INVALID")]).state == "UNSURE"
