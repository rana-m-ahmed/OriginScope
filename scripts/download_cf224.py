"""Download only the fixed official safetensors artifact, checking SHA before atomic finalization."""

import hashlib
import json
import os
import tempfile
import urllib.error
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
    temporary = None
    try:
        with (
            urllib.request.urlopen(url, timeout=60) as source,
            tempfile.NamedTemporaryFile(
                dir=folder, prefix="download-", suffix=".partial", delete=False
            ) as target,
        ):
            temporary = Path(target.name)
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
    except urllib.error.HTTPError as error:
        raise SystemExit(
            f"Checkpoint acquisition failed: checkpoint server returned HTTP {error.code}."
        ) from None
    except urllib.error.URLError as error:
        if str(error.reason).startswith("Tunnel connection failed: 403"):
            raise SystemExit(
                "Checkpoint acquisition failed: the workspace network proxy denied the HTTPS tunnel (HTTP 403)."
            ) from None
        raise SystemExit(
            "Checkpoint acquisition failed: the official model host could not be reached."
        ) from None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
