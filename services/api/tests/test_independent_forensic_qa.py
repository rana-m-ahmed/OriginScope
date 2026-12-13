"""Regression cases for issues found in the independent CPU workbench audit."""

import io
from copy import deepcopy

import pytest
from PIL import Image

from services.api.app.origin_summary import summarize_origin
from services.api.app.report_validation import validate_links
from services.api.app.verdict import verdict
from services.worker.forensics.provenance import PROFILE, normalize
from services.worker.pipeline import Worker

from .conftest import authorization, upload


@pytest.mark.parametrize("mode", ["CMYK", "RGB", "L"])
def test_jpeg_research_only_measures_a_luma_component(client, app, mode):
    pytest.importorskip("jpeglib")
    encoded = io.BytesIO()
    Image.new(mode, (144, 128)).save(encoded, format="JPEG", keep_rgb=mode == "RGB")
    receipt = upload(client, content=encoded.getvalue(), media="image/jpeg").json()
    headers = authorization(receipt)
    result = client.post(
        "/v1/analyses", json={"evidence_id": receipt["evidence_id"], "mode": "deep"}, headers=headers
    )
    assert result.status_code == 202
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    analysis = client.get(f"/v1/analyses/{result.json()['analysis_id']}", headers=headers).json()
    stages = {stage["name"]: stage for stage in analysis["stages"]}
    finding = next((f for f in analysis["findings"] if f["claim_type"] == "JPEG_COEFFICIENT_CONTEXT"), None)
    assert analysis["assessment"]["origin_summary"]["title"] == "Unclear"
    assert stages["integrity"]["status"] == "COMPLETED"
    if mode == "L":
        assert stages["jpeg_coefficients"]["status"] == "COMPLETED"
        assert finding["value"]["shape"] == [144, 128]
    else:
        assert stages["jpeg_coefficients"]["status"] == "NOT_APPLICABLE"
        assert stages["jpeg_coefficients"]["reason_code"] == "JPEG_LUMA_COMPONENT_REQUIRED"
        assert finding is None


def test_duplicate_feature_positions_do_not_inflate_geometric_support():
    np = pytest.importorskip("numpy")
    from services.worker.forensics.copy_move import unique_support

    first = np.array([[5.0, 5], [5.1, 5], [7, 10], [25, 30], [25.1, 30]])
    second = np.array([[45.0, 15], [45.1, 15], [47, 20], [65, 40], [65.1, 40]])
    transform = np.array([[1, 0, 40], [0, 1, 10]])
    a, b = unique_support(first, second, transform)
    assert len(a) == len(b) == 3
    assert np.allclose(b - a, [40, 10])


def test_coordinates_follow_resize_pixel_centers(tmp_path):
    pytest.importorskip("cv2")
    from services.worker.forensics.copy_move import inspect

    from .test_workbench_cpu import repeated_texture

    path = tmp_path / "resized.png"
    repeated_texture().resize((1540, 1120), Image.Resampling.LANCZOS).save(path)
    new = inspect(path)
    old = inspect(path, legacy=True)
    assert new["region_pairs"] and old["region_pairs"]
    pair = new["region_pairs"][0]
    da, db = pair["correspondences"][0]
    for row, expected in zip(pair["a_to_b_affine"], db, strict=True):
        predicted = row[0] * da[0] + row[1] * da[1] + row[2]
        assert abs(predicted - expected) < 4
    assert new["analysis_to_original_offset"] == [
        (scale - 1) / 2 for scale in new["analysis_to_original_scale"]
    ]


@pytest.mark.parametrize(
    "mutate,expected",
    [
        (
            lambda a: a["assessment"]["origin_summary"].update(finding_ids=["unknown"]),
            "UNRESOLVED_REPORT_ORIGIN_SUMMARY",
        ),
        (
            lambda a: a["findings"][0].update(input_original_sha256="wrong"),
            "REPORT_FINDING_IDENTITY_MISMATCH",
        ),
        (lambda a: a["findings"][0].update(evidence_id="other"), "REPORT_FINDING_IDENTITY_MISMATCH"),
        (lambda a: a["findings"][0].update(analysis_id="other"), "REPORT_FINDING_IDENTITY_MISMATCH"),
        (lambda a: a["findings"][0].pop("analysis_id"), "REPORT_FINDING_IDENTITY_MISSING"),
    ],
)
def test_origin_summary_and_measurements_resolve_to_the_same_original(mutate, expected):
    analysis = {
        "analysis_id": "run",
        "evidence_id": "asset",
        "original_sha256": "digest",
        "findings": [
            {
                "finding_id": "f1",
                "analysis_id": "run",
                "evidence_id": "asset",
                "input_original_sha256": "digest",
            }
        ],
        "assessment": {"claims": [], "origin_summary": {"finding_ids": ["f1"]}},
    }
    review = {"panels": [], "references": []}
    validate_links(analysis, review, require_finding_identity=True)
    changed = deepcopy(analysis)
    mutate(changed)
    with pytest.raises(ValueError, match=expected):
        validate_links(changed, review, require_finding_identity=True)


SIGNATURE = "claimSignature.validated"
BINDING = "assertion.dataHash.match"
TRUST = "signingCredential.trusted"
SOURCE_PREFIX = "http://cv.iptc.org/newscodes/digitalsourcetype/"


@pytest.mark.parametrize(
    "success,failure,term,checks,headline",
    [
        (
            [SIGNATURE, BINDING, TRUST],
            [],
            "trainedAlgorithmicMedia",
            ("VALID", "VALID", "UNKNOWN", "UNKNOWN"),
            "AI detected",
        ),
        (
            [SIGNATURE, TRUST],
            [],
            "trainedAlgorithmicMedia",
            ("VALID", "UNKNOWN", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
        (
            [SIGNATURE, TRUST],
            ["assertion.dataHash.mismatch"],
            "trainedAlgorithmicMedia",
            ("VALID", "INVALID", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
        (
            [BINDING, TRUST],
            ["claimSignature.mismatch"],
            "trainedAlgorithmicMedia",
            ("INVALID", "VALID", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
        (
            [SIGNATURE, BINDING],
            ["signingCredential.untrusted"],
            "trainedAlgorithmicMedia",
            ("VALID", "VALID", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
        (
            [SIGNATURE, BINDING, TRUST, "timeStamp.trusted"],
            [],
            "trainedAlgorithmicMedia",
            ("VALID", "VALID", "TRUSTED", "UNKNOWN"),
            "AI detected",
        ),
        (
            [SIGNATURE, BINDING, TRUST],
            ["timeStamp.untrusted"],
            "trainedAlgorithmicMedia",
            ("VALID", "VALID", "UNTRUSTED", "UNKNOWN"),
            "Unclear",
        ),
        (
            [SIGNATURE, BINDING, TRUST],
            ["signingCredential.revoked"],
            "trainedAlgorithmicMedia",
            ("VALID", "VALID", "UNKNOWN", "REVOKED"),
            "Unclear",
        ),
        (
            [SIGNATURE, BINDING, TRUST],
            [],
            "digitalCapture",
            ("VALID", "VALID", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
        (
            [SIGNATURE, BINDING, TRUST],
            [],
            "compositeWithTrainedAlgorithmicMedia",
            ("VALID", "VALID", "UNKNOWN", "UNKNOWN"),
            "Unclear",
        ),
    ],
)
def test_signed_validation_status_matrix(success, failure, term, checks, headline):
    # Synthetic messages exercise the adapter, not the SDK's cryptographic verification.
    assertion = {
        "label": "c2pa.actions",
        "data": {"actions": [{"action": "c2pa.created", "digitalSourceType": SOURCE_PREFIX + term}]},
    }
    record = normalize(
        {
            "active_manifest": "fixture",
            "manifests": {"fixture": {"assertions": [assertion]}},
            "validation_results": {
                "activeManifest": {
                    "success": [{"code": c} for c in success],
                    "failure": [{"code": c} for c in failure],
                }
            },
        },
        {"adapter_id": PROFILE, "sdk_version": "fixture", "policy_id": "fixture", "anchors_sha256": "0" * 64},
    )
    statuses = record.checks
    assert (
        statuses.signature,
        statuses.asset_binding,
        statuses.timestamp_trust,
        statuses.revocation,
    ) == checks
    findings = [
        {"finding_id": "original", "claim_type": "BYTE_INTEGRITY", "value": {}},
        {"finding_id": "signed", "claim_type": "PROVENANCE_PRESENCE", "value": record.model_dump()},
        {"finding_id": "jpeg", "claim_type": "JPEG_COEFFICIENT_CONTEXT", "value": {}},
    ]
    legacy = verdict(findings, policy="origin-verdict-v1").model_dump()
    assert summarize_origin(findings, "COMPLETED", legacy).title == headline
