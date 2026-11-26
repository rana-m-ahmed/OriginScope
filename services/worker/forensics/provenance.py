"""Official C2PA Reader, isolated per call. No default public trust or network fetches."""

import importlib.metadata
import json
import sys
from pathlib import Path

from services.api.app.contracts import ProvenanceChecks, ProvenanceRecord

ACTION_LABELS = frozenset({"c2pa.actions", "c2pa.actions.v2"})
PROFILE = "c2pa-reader-v2"
HASH_LABELS = ("assertion.dataHash", "assertion.bmffHash", "assertion.boxesHash")


def result_state(success, failures, valid_codes, invalid_codes):
    if failures.intersection(invalid_codes):
        return "INVALID"
    if success.intersection(valid_codes):
        return "VALID"
    return "UNKNOWN"


def normalize(store: dict, policy: dict) -> ProvenanceRecord:
    label = store.get("active_manifest")
    active = store.get("manifests", {}).get(label, {})
    validation_results = store.get("validation_results", {})
    results = validation_results.get("activeManifest", {})
    success = {v.get("code") for v in results.get("success", [])}
    failures = {v.get("code") for v in results.get("failure", [])}
    informational = {v.get("code") for v in results.get("informational", [])}
    codes = sorted(c for c in success | failures | informational if isinstance(c, str))
    trust = "UNTRUSTED" if "signingCredential.untrusted" in failures else "UNASSESSED"
    if "signingCredential.trusted" in success:
        trust = "TRUSTED_UNDER_POLICY"
    protected_actions = policy.get("adapter_id") == PROFILE
    signature = result_state(
        success, failures, {"claimSignature.validated"}, {"claimSignature.mismatch", "claimSignature.missing"}
    )
    binding = result_state(
        success, failures, {key + ".match" for key in HASH_LABELS}, {key + ".mismatch" for key in HASH_LABELS}
    )
    if protected_actions and "signingCredential.untrusted" in failures:
        trust = "UNTRUSTED"
    if failures - {"signingCredential.untrusted"} or store.get("validation_state") == "Invalid":
        validation = "INVALID"
    elif signature == "VALID" and binding == "VALID":
        validation = "VALID"
    else:
        validation = "UNSUPPORTED"
    raw_assertions = active.get("assertions", [])
    # Display limits never silently remove decision-relevant actions.
    complete = len(raw_assertions) <= 50
    assertions = []
    for assertion in raw_assertions[:50]:
        label_text = str(assertion.get("label", ""))
        item = {"label": label_text[:120]}
        data = assertion.get("data")
        actions = data.get("actions") if isinstance(data, dict) else None
        if protected_actions and label_text not in ACTION_LABELS:
            if label_text.startswith("c2pa.actions."):
                complete = False
            actions = []
        if not isinstance(actions, list):
            complete = False
            actions = []
        if len(actions) > 30 or any(
            not isinstance(action, dict)
            or any(key in action and not isinstance(action[key], str) for key in ("action", "digitalSourceType"))
            for action in actions[:30]
        ):
            complete = False
        item["actions"] = [
            {k: str(action[k])[:256] for k in ("action", "digitalSourceType") if k in action}
            for action in actions[:30]
            if isinstance(action, dict)
        ]
        assertions.append(item)
    ingredients = [
        {
            "relationship": str(i.get("relationship", ""))[:100],
            "validation_state": str(i.get("validation_state", "UNASSESSED"))[:100],
        }
        for i in active.get("ingredients", [])[:50]
        if isinstance(i, dict)
    ]
    checks = None
    if protected_actions:
        timestamp = (
            "UNTRUSTED" if failures.intersection({"timeStamp.untrusted", "timeStamp.mismatch",
                                                "timeStamp.outsideValidity", "timeStamp.invalid"})
            else "TRUSTED" if "timeStamp.trusted" in success else "UNKNOWN"
        )
        revocation = (
            "REVOKED" if "signingCredential.revoked" in failures
            else "VERIFIED_GOOD" if "signingCredential.ocsp.notRevoked" in success else "UNKNOWN"
        )
        checks = ProvenanceChecks(
            signature=signature,
            asset_binding=binding,
            timestamp_trust=timestamp,
            revocation=revocation,
            ingredient_review="REVIEW_REQUIRED" if ingredients or validation_results.get("ingredientDeltas") else "NONE_RECORDED",
            action_coverage="COMPLETE" if complete else "INCOMPLETE",
        )
    return ProvenanceRecord(
        checks=checks,
        presence="PRESENT" if active else "UNKNOWN",
        validation=validation,
        trust=trust,
        active_manifest=str(label)[:200] if label else None,
        assertions=assertions,
        ingredients=ingredients,
        validation_codes=codes,
        sdk_version=policy["sdk_version"],
        policy_id=policy["policy_id"],
        anchors_sha256=policy["anchors_sha256"],
    )


def inspect_provenance(path: Path, media_type: str, policy: dict) -> ProvenanceRecord:
    import c2pa

    if importlib.metadata.version("c2pa-python") != policy["sdk_version"]:
        raise ValueError("C2PA_VERSION_CHANGED")
    try:
        with (
            c2pa.Context.from_dict(policy["settings"]) as context,
            path.open("rb") as stream,
            c2pa.Reader(media_type, stream, context=context) as reader,
        ):
            raw = reader.json()
            if len(raw.encode()) > 2 * 1024 * 1024:
                raise ValueError("C2PA_MANIFEST_LIMIT")
            return normalize(json.loads(raw), policy)
    except c2pa.C2paError.ManifestNotFound:
        return ProvenanceRecord(
            presence="ABSENT",
            validation="NOT_APPLICABLE",
            trust="UNASSESSED",
            sdk_version=policy["sdk_version"],
            policy_id=policy["policy_id"],
            anchors_sha256=policy["anchors_sha256"],
        )
    except c2pa.C2paError.RemoteManifest:
        return ProvenanceRecord(
            presence="UNKNOWN",
            validation="UNSUPPORTED",
            trust="UNASSESSED",
            validation_codes=["REMOTE_MANIFEST_FETCH_DISABLED"],
            sdk_version=policy["sdk_version"],
            policy_id=policy["policy_id"],
            anchors_sha256=policy["anchors_sha256"],
        )
    except c2pa.C2paError as exc:
        # SDK 0.39 maps the Rust "Remote:" variant to the base error, not RemoteManifest.
        # This is a known pinned-version condition, never a substitute for arbitrary parse errors.
        if str(exc).startswith("Remote: must fetch remote manifests from url "):
            return ProvenanceRecord(
                presence="UNKNOWN",
                validation="UNSUPPORTED",
                trust="UNASSESSED",
                validation_codes=["REMOTE_MANIFEST_FETCH_DISABLED"],
                sdk_version=policy["sdk_version"],
                policy_id=policy["policy_id"],
                anchors_sha256=policy["anchors_sha256"],
            )
        raise


def main():
    policy = json.loads(sys.stdin.buffer.read(131072))
    try:
        result = inspect_provenance(Path(sys.argv[1]), sys.argv[2], policy)
        print(result.model_dump_json())
    except Exception:  # noqa: BLE001 -- native parser errors must not disclose paths, claims or certificate data
        print(json.dumps({"error": "C2PA_PARSE_ERROR"}))
        sys.exit(2)


if __name__ == "__main__":
    main()
