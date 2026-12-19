"""Resilient worker loop with heartbeats, bounded maintenance, structured logging and optional prewarm."""

import argparse
import logging
import os
import sqlite3
import threading
import time

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.evidence import EvidenceStore

from .pipeline import Worker

LOG = logging.getLogger("originscope.worker")
MAINTENANCE_INTERVAL_SECONDS = 300.0


def _configure_logging() -> None:
    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=os.getenv("ORIGINSCOPE_LOG_LEVEL", "INFO").upper(),
            format="%(asctime)s %(levelname)s %(name)s %(message)s",
        )


def _prewarm_models(worker: Worker) -> None:
    from services.api.app.model_registry import dinov3_qualification, qualification

    if qualification(worker.settings) is not None and worker.cf224 is None:
        try:
            from .inference.isolated import IsolatedCF224

            worker.cf224 = IsolatedCF224(
                worker.settings.data_dir / "models" / "commfor-224" / "model.safetensors"
            )
            LOG.info("prewarm_ready model=cf-224")
        except Exception as exc:  # noqa: BLE001 -- prewarm must never prevent worker startup
            LOG.warning("prewarm_failed model=cf-224 reason=%s", getattr(exc, "code", type(exc).__name__))
    if dinov3_qualification(worker.settings) is not None and worker.dinov3 is None:
        try:
            from .inference.isolated_dinov3 import IsolatedDINOv3

            worker.dinov3 = IsolatedDINOv3(worker.settings.data_dir / "models" / "dinov3l-lora")
            LOG.info("prewarm_ready model=fvt-639")
        except Exception as exc:  # noqa: BLE001 -- prewarm must never prevent worker startup
            LOG.warning("prewarm_failed model=fvt-639 reason=%s", getattr(exc, "code", type(exc).__name__))


def main():
    _configure_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--once", action="store_true", help="Process at most one queued analysis or report and exit"
    )
    args = parser.parse_args()
    settings = Settings()
    database = Database(settings.data_dir)
    worker = Worker(settings, database, EvidenceStore(settings, database))
    stop = threading.Event()
    LOG.info("worker_started worker_id=%s data_dir=%s", worker.worker_id, settings.data_dir)

    def write_heartbeat():
        with database.transaction() as db:
            db.execute(
                "INSERT OR REPLACE INTO worker_heartbeats VALUES (?,?)",
                (worker.worker_id, time.time()),
            )

    def heartbeat():
        while not stop.wait(10):
            try:
                write_heartbeat()
            except sqlite3.Error as exc:
                LOG.warning("heartbeat_failed error=%s", type(exc).__name__)

    try:
        write_heartbeat()
        database.prune_runtime_tables()
    except sqlite3.Error as exc:
        LOG.warning("startup_housekeeping_failed error=%s", type(exc).__name__)

    thread = threading.Thread(target=heartbeat, daemon=True)
    thread.start()
    last_maintenance = time.monotonic()
    try:
        if not args.once and os.getenv("ORIGINSCOPE_PREWARM_MODELS", "0") == "1":
            _prewarm_models(worker)
        while True:
            try:
                worked = worker.process_one()
                now = time.monotonic()
                if now - last_maintenance >= MAINTENANCE_INTERVAL_SECONDS:
                    database.prune_runtime_tables()
                    last_maintenance = now
            except sqlite3.Error as exc:
                LOG.warning("worker_db_error error=%s", type(exc).__name__)
                if args.once:
                    raise
                stop.wait(2)
                continue
            except Exception as exc:
                LOG.exception("worker_loop_error error=%s", type(exc).__name__)
                if args.once:
                    raise
                stop.wait(2)
                continue
            if args.once:
                return
            if not worked:
                stop.wait(1)
    finally:
        stop.set()
        thread.join(timeout=2)
        for model_name, handle in (("cf-224", worker.cf224), ("fvt-639", worker.dinov3)):
            if handle is not None and hasattr(handle, "close"):
                try:
                    handle.close()
                except Exception as exc:  # noqa: BLE001
                    LOG.warning("model_close_failed model=%s error=%s", model_name, type(exc).__name__)
        LOG.info("worker_stopped worker_id=%s", worker.worker_id)


if __name__ == "__main__":
    main()
