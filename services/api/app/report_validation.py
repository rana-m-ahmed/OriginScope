"""Shared evidence-link validation at snapshot, renderer and offline bundle boundaries."""

import json

RENDER_INPUT_LIMIT = 2 * 1024 * 1024


def render_request(snapshot: bytes, digest: str) -> bytes:
    """Preserve canonical UTF-8 snapshot bytes without a second escaping expansion."""
    payload = b'{"snapshot":' + snapshot + b',"snapshot_sha256":' + json.dumps(digest).encode() + b"}"
    if len(payload) > RENDER_INPUT_LIMIT:
        raise ValueError("REPORT_INPUT_LIMIT")
    return payload


def validate_links(analysis, review, *, require_references=False, require_finding_identity=False):
    findings = [f["finding_id"] for f in analysis["findings"]]
    if len(findings) != len(set(findings)):
        raise ValueError("DUPLICATE_REPORT_FINDING")
    ids = set(findings)
    for finding in analysis["findings"]:
        for field, identity in (
            ("analysis_id", "analysis_id"),
            ("evidence_id", "evidence_id"),
            ("input_original_sha256", "original_sha256"),
        ):
            if require_finding_identity and (identity not in analysis or field not in finding):
                raise ValueError("REPORT_FINDING_IDENTITY_MISSING")
            if identity in analysis and field in finding and finding[field] != analysis[identity]:
                raise ValueError("REPORT_FINDING_IDENTITY_MISMATCH")
    references = [r["reference_id"] for r in review["references"]]
    if len(references) != len(set(references)):
        raise ValueError("DUPLICATE_REPORT_REFERENCE")
    refs = set(references)
    for panel in review["panels"]:
        if not panel["finding_ids"] or not set(panel["finding_ids"]) <= ids:
            raise ValueError("UNRESOLVED_REPORT_PANEL")
        if (require_references and not panel["reference_ids"]) or not set(panel["reference_ids"]) <= refs:
            raise ValueError("UNRESOLVED_REPORT_REFERENCE")
    if not set(review.get("conclusion_finding_ids", [])) <= ids:
        raise ValueError("UNRESOLVED_REPORT_CONCLUSION")
    verdict = analysis["assessment"].get("verdict")
    if verdict and (not set(verdict["finding_ids"]) <= ids or not set(verdict["reference_ids"]) <= refs):
        raise ValueError("UNRESOLVED_REPORT_VERDICT")
    summary = analysis["assessment"].get("origin_summary")
    if summary and not set(summary["finding_ids"]) <= ids:
        raise ValueError("UNRESOLVED_REPORT_ORIGIN_SUMMARY")
    for claim in analysis["assessment"]["claims"]:
        if not claim["finding_ids"] or not set(claim["finding_ids"]) <= ids:
            raise ValueError("UNRESOLVED_REPORT_CLAIM")
    for group in analysis["assessment"].get("evidence_groups", []):
        if not group["finding_ids"] or not set(group["finding_ids"]) <= ids:
            raise ValueError("UNRESOLVED_REPORT_EVIDENCE_GROUP")
