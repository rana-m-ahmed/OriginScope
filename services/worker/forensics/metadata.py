"""Read a privacy-conservative allowlist; GPS, serials, comments and owner names never enter findings."""

import hashlib
import json
import os
import shutil
from pathlib import Path

from services.worker.processes import ProcessFailure, run_bounded

ROOT = Path(__file__).resolve().parents[3]
TAGS = (
    "Make",
    "Model",
    "Software",
    "DateTimeOriginal",
    "CreateDate",
    "ModifyDate",
    "Orientation",
    "ExposureTime",
    "FNumber",
    "ISO",
    "FocalLength",
    "LensModel",
    "DigitalSourceType",
)
POLICY = {"id": "metadata-allowlist-v1", "tags": TAGS, "location_policy": "redacted", "max_value_chars": 512}


def tool_info() -> dict | None:
    explicit = os.getenv("ORIGINSCOPE_EXIFTOOL")
    if explicit:
        path = Path(explicit).resolve()
    else:
        receipt = ROOT / ".tools/exiftool/receipt.json"
        if receipt.exists():
            config = json.loads(receipt.read_text())
            path = ROOT / config["executable_relative_path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != config["executable_sha256"]:
                raise ProcessFailure("EXIFTOOL_CHECKSUM_MISMATCH")
        elif found := shutil.which("exiftool"):
            path = Path(found)
        else:
            return None
    version = run_bounded([str(path), "-ver"], timeout=10, max_output=100).decode().strip()
    return {
        "path": str(path),
        "version": version,
        "executable_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def inspect_metadata(path: Path, tool: dict, *, encoded_size=None) -> dict:
    grouping = ["-a", "-G1:4"] if encoded_size else ["-G1"]
    tags = (*TAGS, "ExifImageWidth", "ExifImageHeight") if encoded_size else TAGS
    payload = run_bounded(
        [
            tool["path"],
            "-j",
            *grouping,
            "-s",
            "-n",
            "-charset",
            "exiftool=UTF8",
            *["-" + tag for tag in tags],
            str(path.resolve()),
        ],
        timeout=15,
    )
    rows = json.loads(payload)
    if len(rows) != 1 or not isinstance(rows[0], dict):
        raise ProcessFailure("METADATA_INVALID_OUTPUT")
    fields = {}
    for key, value in rows[0].items():
        if key.split(":")[-1] in tags and isinstance(value, (str, int, float)):
            text = str(value)
            fields[key] = "".join(
                c
                for c in text
                if c.isprintable() and c not in "\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
            )[:512]
    mismatches = []
    if encoded_size:
        for tag, dimension in zip(("ExifImageWidth", "ExifImageHeight"), encoded_size, strict=True):
            for key, value in fields.items():
                if key.split(":")[-1] == tag and value.isascii() and value.isdecimal() and int(value) != dimension:
                    mismatches.append({
                        "rule": "declared-exif-dimension-v1", "tag": key, "declared": int(value),
                        "encoded": dimension, "units": "pixels",
                        "context": "An export, crop or stale tag can explain this difference.",
                    })
    return {
        "fields": fields,
        "privacy": "GPS, serial numbers, ownership, free text and unlisted fields excluded",
        "tool_version": tool["version"],
        "tool_sha256": tool["executable_sha256"],
        "policy": "metadata-allowlist-v2" if encoded_size else POLICY["id"],
        **({"consistency": mismatches, "grouping": "ExifTool group families 1 and 4",
            "raw_scope": "Sanitized allowlisted values returned by ExifTool with numeric printing"}
           if encoded_size else {}),
    }
