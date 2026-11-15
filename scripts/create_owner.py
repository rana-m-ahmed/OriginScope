"""Local-only administrative bootstrap. Writes the raw key only to an ignored private local file."""

import argparse
import json
import os
from pathlib import Path

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.owners import create_owner


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="Local analyst")
    parser.add_argument("--output", type=Path, default=Path(".data/private-owner.json"))
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Owner file already exists; choose a new output path to create another owner.")
    settings = Settings()
    info, token = create_owner(Database(settings.data_dir), args.label)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
        json.dump({**info.model_dump(), "access_token": token}, handle, indent=2)
    print("Created private owner", info.owner_id, "and saved its key to", args.output)


if __name__ == "__main__":
    main()
