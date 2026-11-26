"""Independently verify an exported private-safe reviewer bundle without running the server."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from services.api.app.report_validation import validate_links


def verify(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        if (
            set(archive.namelist()) != {"report.pdf", "report.json", "receipt.json"}
            or len(archive.namelist()) != 3
        ):
            raise ValueError("Unexpected or duplicate bundle entries")
        if sum(info.file_size for info in archive.infolist()) > 16 * 1024 * 1024:
            raise ValueError("Bundle exceeds verification size budget")
        receipt = json.loads(archive.read("receipt.json"))
        if set(receipt["artifacts"]) != {"report.pdf", "report.json"}:
            raise ValueError("Incomplete detached artifact manifest")
        for name, expected in receipt["artifacts"].items():
            data = archive.read(name)
            if len(data) != expected["size"] or hashlib.sha256(data).hexdigest() != expected["sha256"]:
                raise ValueError("Artifact digest or length mismatch: " + name)
        snapshot = json.loads(archive.read("report.json"))
        if receipt["snapshot_sha256"] != hashlib.sha256(archive.read("report.json")).hexdigest():
            raise ValueError("Snapshot digest mismatch")
        if (snapshot["report_id"], snapshot["version"]) != (receipt["report_id"], receipt["version"]):
            raise ValueError("Report identity mismatch")
        findings = {f["finding_id"] for f in snapshot["analysis"]["findings"]}
        if snapshot.get("review"):
            validate_links(
                snapshot["analysis"],
                snapshot["review"],
                require_finding_identity=snapshot.get("schema_version") in ("report-v10", "report-v11"),
                require_references=snapshot.get("schema_version") in ("report-v4", "report-v5", "report-v6", "report-v7", "report-v8", "report-v9", "report-v10", "report-v11"),
            )
        if snapshot.get("reader_document"):
            from services.api.app.report_document import snapshot_document

            snapshot_document(snapshot)
        if verdict := snapshot["analysis"]["assessment"].get("verdict"):
            if not set(verdict["finding_ids"]) <= findings:
                raise ValueError("Unresolved verdict finding references")
            references = {r["reference_id"] for r in snapshot["review"]["references"]}
            if not set(verdict["reference_ids"]) <= references:
                raise ValueError("Unresolved verdict scientific references")
        if any(
            not c["finding_ids"] or not set(c["finding_ids"]) <= findings
            for c in snapshot["analysis"]["assessment"]["claims"]
        ):
            raise ValueError("Unresolved claim references")
        if review := snapshot.get("review"):
            references = {r["reference_id"] for r in review["references"]}
            for panel in review["panels"]:
                if not panel["finding_ids"] or not set(panel["finding_ids"]) <= findings:
                    raise ValueError("Unresolved interpretation finding references")
                if not set(panel["reference_ids"]) <= references:
                    raise ValueError("Unresolved scientific references")
        return {
            "status": "BYTE_AND_REFERENCE_CHECKS_PASSED",
            "report_id": receipt["report_id"],
            "scope": "Checks internal consistency, not authenticity or a trusted signature on this receipt.",
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.bundle), indent=2))
