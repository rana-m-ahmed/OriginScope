"""Install the official Windows portable tool locally; no system PATH or global installation changes."""

import argparse
import base64
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile
from pathlib import Path

VERSION = "13.63"
ARCHIVE_SHA256 = "7a4bff4b1d6ee15adef882837847f76c0ed23228d294feed285939b6c9b293bd"
URL = "https://downloads.sourceforge.net/project/exiftool/exiftool-13.63_64.zip"
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=("official", "npm"), default="npm")
    args = parser.parse_args()
    if os.name != "nt":
        raise SystemExit(
            "This installer is for Windows. Use your platform ExifTool package and ORIGINSCOPE_EXIFTOOL."
        )
    target = ROOT / ".tools" / "exiftool"
    target.mkdir(parents=True, exist_ok=True)
    npm_url = "https://registry.npmjs.org/exiftool-vendored.exe/-/exiftool-vendored.exe-13.63.0.tgz"
    npm_sha512 = "bg4uG2cHIcDu7TgT4HpALGztPu7wtOLZorCHuT/qYGaAMchumVgHKasec+JkDOE0jHjyaE7/kwOw+NGmqKc18Q=="
    url = npm_url if args.source == "npm" else URL
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read(20 * 1024 * 1024 + 1)
    if args.source == "npm":
        if base64.b64encode(hashlib.sha512(data).digest()).decode() != npm_sha512:
            raise SystemExit("Pinned npm distribution integrity mismatch")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            archive.extractall(target, filter="data")
        executable = target / "package/bin/exiftool.exe"
    else:
        if hashlib.sha256(data).hexdigest() != ARCHIVE_SHA256:
            raise SystemExit("Official ExifTool archive checksum mismatch")
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for member in archive.infolist():
                if not (target / member.filename).resolve().is_relative_to(target.resolve()):
                    raise SystemExit("Unsafe portable archive entry")
            archive.extractall(target)
        source = next(target.rglob("exiftool(-k).exe"))
        executable = source.with_name("exiftool.exe")
        shutil.copyfile(source, executable)
    version = subprocess.check_output([str(executable), "-ver"], timeout=10).decode().strip()
    if version != VERSION:
        raise SystemExit("Unexpected ExifTool version")
    receipt = {
        "version": version,
        "url": url,
        "distribution": "exiftool-vendored.exe npm mirror"
        if args.source == "npm"
        else "official Windows archive",
        "archive_sha256": hashlib.sha256(data).hexdigest(),
        "distribution_sha512": npm_sha512 if args.source == "npm" else None,
        "executable_relative_path": executable.relative_to(ROOT).as_posix(),
        "executable_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
    }
    (target / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print("Installed verified ExifTool", version, "locally in .tools/exiftool")


if __name__ == "__main__":
    main()
