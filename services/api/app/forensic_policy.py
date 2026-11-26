"""Freeze parser identities and explicit trust policy with each new analysis revision."""

import hashlib
import importlib.metadata
from pathlib import Path


def snapshot(settings) -> dict:
    from services.worker.forensics.metadata import POLICY, tool_info
    from services.worker.forensics.provenance import PROFILE
    from services.worker.processes import ProcessFailure

    try:
        tool = tool_info()
        metadata = {
            "enabled": bool(tool),
            "policy": POLICY,
            "version": tool["version"] if tool else None,
            "executable_sha256": tool["executable_sha256"] if tool else None,
            "adapter_id": "exiftool-allowlist-v2",
        }
    except (OSError, ValueError, ProcessFailure):
        metadata = {"enabled": False, "reason": "EXIFTOOL_CONFIGURATION_ERROR", "policy": POLICY}
    try:
        sdk_version = importlib.metadata.version("c2pa-python")
    except importlib.metadata.PackageNotFoundError:
        sdk_version = None
    anchor_path = (
        settings.trust_anchors or Path(__file__).resolve().parents[3] / "policies/default-deny-anchor.pem"
    )
    anchors = anchor_path.read_text(encoding="utf-8")
    trust_hash = hashlib.sha256(anchors.encode()).hexdigest()
    return {
        "metadata": metadata,
        "c2pa": {
            "enabled": sdk_version is not None,
            "sdk_version": sdk_version,
            "adapter_id": PROFILE,
            "policy_id": "explicit-local-anchors-v1",
            "anchors_sha256": trust_hash,
            "settings": {
                "verify": {
                    "verify_after_reading": True,
                    "verify_trust": True,
                    "verify_timestamp_trust": True,
                    "remote_manifest_fetch": False,
                    "ocsp_fetch": False,
                },
                "trust": {"trust_anchors": anchors},
                "core": {"allowed_network_hosts": []},
            },
        },
    }
