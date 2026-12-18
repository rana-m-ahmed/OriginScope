import argparse
import sqlite3
import threading
import time

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.evidence import EvidenceStore

from .pipeline import Worker


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--once", action="store_true", help="Process at most one queued analysis or report and exit"
    )
    args = parser.parse_args()
    settings = Settings()
    database = Database(settings.data_dir)
    worker = Worker(settings, database, EvidenceStore(settings, database))
    stop = threading.Event()

    def heartbeat():
        while not stop.wait(10):
            try:
                with database.transaction() as db:
                    db.execute(
                        "INSERT OR REPLACE INTO worker_heartbeats VALUES (?,?)",
                        (worker.worker_id, time.time()),
                    )
            except sqlite3.Error:
                continue  # Readiness expires if storage is unavailable; do not claim successful progress.

    thread = threading.Thread(target=heartbeat, daemon=True)
    thread.start()
    try:
        while True:
            worked = worker.process_one()
            if args.once:
                return
            if not worked:
                stop.wait(1)
    finally:
        stop.set()
        thread.join(timeout=2)
        if worker.cf224 is not None and hasattr(worker.cf224, "close"):
            worker.cf224.close()
        if getattr(worker, "dinov3", None) is not None and hasattr(worker.dinov3, "close"):
            worker.dinov3.close()


if __name__ == "__main__":
    main()
