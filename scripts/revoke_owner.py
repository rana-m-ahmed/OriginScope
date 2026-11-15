"""Local administrator revokes all workspace keys for one exact owner ID."""

import argparse

from services.api.app.config import Settings
from services.api.app.database import Database


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("owner_id")
    args = parser.parse_args()
    with Database(Settings().data_dir).transaction() as db:
        if not db.execute("SELECT 1 FROM owners WHERE owner_id=?", (args.owner_id,)).fetchone():
            raise SystemExit("Owner not found; nothing changed.")
        db.execute("UPDATE owner_keys SET revoked=1 WHERE owner_id=?", (args.owner_id,))
    print("Revoked workspace access for", args.owner_id)


if __name__ == "__main__":
    main()
