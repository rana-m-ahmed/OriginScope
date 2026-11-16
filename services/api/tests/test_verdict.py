import pytest

from services.api.app.verdict import verdict

from .test_interpretation import finding

PREFIX = "http://cv.iptc.org/newscodes/digitalsourcetype/"


def declaration(term, *, validation="VALID", trust="TRUSTED_UNDER_POLICY", identifier="signed"):
    return finding(
        "PROVENANCE_PRESENCE",
        {
            "validation": validation,
            "trust": trust,
            "assertions": [{"actions": [{"digitalSourceType": PREFIX + term}]}],
        },
        identifier=identifier,
    )


@pytest.mark.parametrize(
    "term,code",
    [
        ("trainedAlgorithmicMedia", "AI_GENERATION_DECLARED"),
        ("compositeWithTrainedAlgorithmicMedia", "AI_EDITING_DECLARED"),
        ("digitalCapture", "CAMERA_CAPTURE_DECLARED"),
        ("computationalCapture", "CAMERA_CAPTURE_DECLARED"),
    ],
)
def test_exact_signed_source_declarations_have_scoped_verdicts(term, code):
    result = verdict([declaration(term)])
    assert result.code == code and result.finding_ids == ["signed"]
    assert result.reference_ids == ["R1", "R7"]
    assert result.model_decision == "NOT_CALIBRATED"
    if code == "CAMERA_CAPTURE_DECLARED":
        assert "AI editing" in result.explanation and result.color != "GREEN"


@pytest.mark.parametrize("validation", ["INVALID", "ERROR", "UNSUPPORTED", "NOT_APPLICABLE"])
def test_invalid_or_unavailable_credentials_never_decide_origin(validation):
    assert verdict([declaration("trainedAlgorithmicMedia", validation=validation)]).code == "INCONCLUSIVE"


def test_pending_untrusted_camera_and_unvalidated_scores_abstain():
    assert verdict([declaration("trainedAlgorithmicMedia")], "RUNNING").code == "PENDING"
    assert verdict([declaration("digitalCapture", trust="UNTRUSTED")]).code == "INCONCLUSIVE"
    for score in (0, 0.01, 0.5, 0.99, 1):
        result = verdict(
            [
                finding("MODEL_ORIGIN_SIGNAL", {"sigmoid_score": score, "raw_logit": 100}),
                finding("METADATA_DECLARED", {"fields": {}}, identifier="metadata"),
            ]
        )
        assert result.code == "INCONCLUSIVE" and result.finding_ids == []


def test_editing_wins_over_camera_and_editable_ai_stays_unverified():
    result = verdict(
        [
            declaration("digitalCapture", identifier="camera"),
            declaration("compositeWithTrainedAlgorithmicMedia", identifier="editing"),
        ]
    )
    assert result.code == "AI_EDITING_DECLARED" and result.finding_ids == ["editing"]
    editable = finding(
        "METADATA_DECLARED",
        {"fields": {"XMP:DigitalSourceType": PREFIX + "trainedAlgorithmicMedia"}},
        identifier="tag",
    )
    result = verdict([declaration("digitalCapture"), editable])
    assert result.code == "AI_USE_UNVERIFIED" and result.finding_ids == ["tag"]
    assert verdict([declaration("trainedAlgorithmicMedia", trust="UNTRUSTED")]).signer_trust == "UNTRUSTED"
    assert verdict([declaration("digitalCapture?fake=1")]).code == "INCONCLUSIVE"
