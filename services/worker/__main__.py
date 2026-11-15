import argparse
import time

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.evidence import EvidenceStore

from .pipeline import Worker


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Process at most one queued analysis or report and exit")
    args = parser.parse_args()
    settings = Settings()
    database = Database(settings.data_dir)
    worker = Worker(settings, database, EvidenceStore(settings, database))
    while True:
        worked = worker.process_one()
        if args.once:
            return
        if not worked:
            time.sleep(1)


if __name__ == "__main__":
    main()
