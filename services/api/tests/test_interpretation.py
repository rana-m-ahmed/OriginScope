import copy

import pytest

from services.api.app.contracts import EvidenceReview
from services.api.app.interpretation import review
from services.api.app.source_types import generative_declaration


def finding(kind, value, method="qa", identifier="qa-1"):
    return {
        "finding_id": identifier,
        "claim_type": kind,
        "value": value,
        "summary": "QA observation",
        "method_id": method,
    }


def test_missing_metadata_credentials_never_become_ai_evidence():
    findings = [
        finding("METADATA_DECLARED", {"fields": {}}),
        finding(
            "PROVENANCE_PRESENCE",
            {"presence": "ABSENT", "validation": "NOT_APPLICABLE", "trust": "UNASSESSED"},
            identifier="qa-2",
        ),
    ]
    result = EvidenceReview.model_validate(review(findings, []))
    assert all(p.origin_relevance == "NO_ORIGIN_CONCLUSION" for p in result.panels)
    assert all(p.weight == "CONTEXT_ONLY" for p in result.panels)
    assert not result.conclusion_finding_ids
    assert "do not establish" in result.conclusion


@pytest.mark.parametrize(
    "validation,trust,expected",
    [
        ("VALID", "TRUSTED_UNDER_POLICY", "STRONG_WITHIN_SCOPE"),
        ("VALID", "UNTRUSTED", "QUALIFIED_ASSERTION"),
        ("INVALID", "TRUSTED_UNDER_POLICY", "CONTEXT_ONLY"),
    ],
)
def test_c2pa_weight_is_scoped_and_invalid_claims_do_not_establish_generation(validation, trust, expected):
    value = {
        "presence": "PRESENT",
        "validation": validation,
        "trust": trust,
        "assertions": [
            {
                "actions": [
                    {
                        "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
                    }
                ]
            }
        ],
    }
    result = review([finding("PROVENANCE_PRESENCE", value)], [])
    panel = result["panels"][0]
    assert panel["weight"] == expected
    assert "scene" in panel["alternative_view"] or "pictured event" in panel["alternative_view"]
    assert (panel["origin_relevance"] == "SIGNED_GENERATIVE_ASSERTION") == (validation == "VALID")


def test_vocab_distinguishes_generated_edited_and_non_generative_capture():
    prefix = "http://cv.iptc.org/newscodes/digitalsourcetype/"
    assert generative_declaration(prefix + "trainedAlgorithmicMedia")
    assert "Edited" in generative_declaration(prefix + "compositeWithTrainedAlgorithmicMedia")
    assert generative_declaration(prefix + "computationalCapture") is None
    assert generative_declaration(prefix + "algorithmicMedia") is None
    assert generative_declaration("http://evil.example/" + "trainedAlgorithmicMedia") is None
    assert generative_declaration(prefix + "trainedAlgorithmicMedia?camera=true") is None


def test_editable_ai_declaration_is_visible_but_unverified():
    f = finding(
        "METADATA_DECLARED",
        {
            "fields": {
                "XMP-iptcExt:DigitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/compositeWithTrainedAlgorithmicMedia"
            }
        },
    )
    result = review([f], [])
    assert result["panels"][0]["origin_relevance"] == "EDITABLE_GENERATIVE_DECLARATION"
    assert result["panels"][0]["weight"] == "CONTEXT_ONLY"
    assert "unverified" in result["conclusion"]
    assert "R7" in result["panels"][0]["reference_ids"]


def test_references_examples_and_gaps_are_explicit_and_non_mutating():
    source = [finding("MODEL_ORIGIN_SIGNAL", {"raw_logit": 5.0, "sigmoid_score": 0.99})]
    before = copy.deepcopy(source)
    stages = [
        {"name": "cf224", "status": "COMPLETED"},
        {"name": "stability", "status": "UNSUPPORTED", "reason_code": "MODEL_NOT_QUALIFIED"},
    ]
    result = review(source, stages)
    assert source == before
    ids = {ref["reference_id"] for ref in result["references"]}
    assert all(set(p["reference_ids"]) <= ids for p in result["panels"])
    assert all(p["example"].startswith("Hypothetical example:") for p in result["panels"])
    assert all(p["finding_ids"] for p in result["panels"])
    assert any(g["method"] == "stability" for g in result["coverage_gaps"])
    assert result["panels"][0]["weight"] == "EXPERIMENTAL_SIGNAL"
    assert result["policy_id"] == "human-evidence-review-v3"
    assert result["panels"][0]["title"] == "Soko-786 statistical response"
    assert "calibrated probability" in result["panels"][0]["meaning"]
    assert "0.99%" not in result["panels"][0]["meaning"]
