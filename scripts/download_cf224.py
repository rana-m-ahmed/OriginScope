"""Download only the fixed official safetensors artifact, checking SHA before atomic finalization."""

import hashlib
import json
import os
import urllib.request
from pathlib import Path

from services.api.app.config import Settings


def main():
    manifest = json.loads(Path("ml/cf224-manifest.json").read_text())
    folder = Settings().data_dir / "models" / "commfor-224"
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / "model.safetensors"
    if destination.exists():
        with destination.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() == manifest["weights_sha256"]:
                print("Pinned checkpoint already present and verified.")
                return
    url = f"https://huggingface.co/OwensLab/commfor-model-224/resolve/{manifest['weights_revision']}/model.safetensors"
    temporary = folder / "download.partial"
    try:
        with urllib.request.urlopen(url, timeout=60) as source, temporary.open("wb") as target:
            digest, size = hashlib.sha256(), 0
            while chunk := source.read(1024 * 1024):
                size += len(chunk)
                if size > 100 * 1024 * 1024:
                    raise ValueError("Artifact exceeds expected size bound")
                digest.update(chunk)
                target.write(chunk)
            target.flush()
            os.fsync(target.fileno())
        if digest.hexdigest() != manifest["weights_sha256"]:
            raise ValueError("Official artifact hash differs from pinned manifest")
        os.replace(temporary, destination)
        print("Official checkpoint downloaded and SHA-256 verified.")
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
