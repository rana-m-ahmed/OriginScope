"""Fetch the manifest's pinned public source bytes into an offline experiment directory."""

import argparse
import hashlib
import json
import tempfile
import urllib.request
from pathlib import Path


def prepare(manifest, experiment):
    sources = experiment / "sources"
    sources.mkdir(parents=True, exist_ok=True)
    for record in json.loads(manifest.read_bytes()):
        if "exclude_as_related_to" in record:
            continue
        path = sources / record["name"]
        if not path.exists():
            with urllib.request.urlopen(record["url"], timeout=30) as response:
                payload = response.read(32 * 1024 * 1024 + 1)
            if hashlib.sha256(payload).hexdigest() != record["sha256"]:
                raise ValueError(f"Downloaded bytes differ for {path.name}")
            with tempfile.NamedTemporaryFile(dir=sources, delete=False) as output:
                output.write(payload)
            Path(output.name).replace(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"Existing bytes differ for {path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("experiment", type=Path)
    options = parser.parse_args()
    prepare(options.manifest, options.experiment)
