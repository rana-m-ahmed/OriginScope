"""Report jobs share DB-authoritative intent, bounded leases and stale-worker fencing."""

import hashlib
import json
import sys
import time
from uuid import uuid4

from services.api.app.report_validation import render_request
from services.worker.processes import ProcessFailure, run_bounded


def process_one(worker) -> bool:
    database, settings = worker.database, worker.settings
    now = time.time()
    with database.transaction() as db:
        stale = db.execute(
            "SELECT * FROM reports WHERE status='RUNNING' AND lease_until<?", (now,)
        ).fetchall()
        for row in stale:
            db.execute(
                "UPDATE reports SET status=?,reason_code=?,lease_token=NULL,lease_until=NULL,finished_at=? WHERE report_id=?",
                (
                    "ERROR" if row["attempts"] >= settings.max_attempts else "QUEUED",
                    "REPORT_RETRY_EXHAUSTED" if row["attempts"] >= settings.max_attempts else None,
                    now if row["attempts"] >= settings.max_attempts else None,
                    row["report_id"],
                ),
            )
        row = db.execute("SELECT * FROM reports WHERE status='QUEUED' ORDER BY created_at LIMIT 1").fetchone()
        if not row:
            return False
        row, lease = dict(row), str(uuid4())
        db.execute(
            "UPDATE reports SET status='RUNNING',attempts=attempts+1,lease_token=?,lease_until=? WHERE report_id=?",
            (lease, now + settings.lease_seconds, row["report_id"]),
        )
    try:
        snapshot_bytes = bytes(row["snapshot"])
        if hashlib.sha256(snapshot_bytes).hexdigest() != row["snapshot_sha256"]:
            raise ProcessFailure("REPORT_SNAPSHOT_MISMATCH")
        payload = render_request(snapshot_bytes, row["snapshot_sha256"])
        pdf = run_bounded(
            [sys.executable, "-m", "services.worker.reporting.render"],
            stdin=payload,
            timeout=25,
            max_output=4 * 1024 * 1024,
        )
        if not pdf.startswith(b"%PDF-") or not pdf.rstrip().endswith(b"%%EOF"):
            raise ProcessFailure("REPORT_ARTIFACT_INVALID")
        pdf_sha, json_sha = hashlib.sha256(pdf).hexdigest(), hashlib.sha256(snapshot_bytes).hexdigest()
        receipt = json.dumps(
            {
                "schema_version": "artifact-receipt-v1",
                "report_id": row["report_id"],
                "version": row["version"],
                "snapshot_sha256": row["snapshot_sha256"],
                "artifacts": {
                    "report.pdf": {"sha256": pdf_sha, "size": len(pdf)},
                    "report.json": {"sha256": json_sha, "size": len(snapshot_bytes)},
                },
                "scope": "Byte integrity only; no authenticity certification.",
            },
            sort_keys=True,
        ).encode()
        error = None
    except ProcessFailure as exc:
        error = exc.code
    except OSError:
        error = "REPORT_PROCESS_UNAVAILABLE"
    except ValueError as exc:
        error = "REPORT_INPUT_LIMIT" if str(exc) == "REPORT_INPUT_LIMIT" else "REPORT_RENDER_FAILED"
    with database.transaction() as db:
        current = db.execute("SELECT * FROM reports WHERE report_id=?", (row["report_id"],)).fetchone()
        if (
            not current
            or current["status"] != "RUNNING"
            or current["lease_token"] != lease
            or current["lease_until"] < time.time()
        ):
            return True
        if error:
            retry = (
                error
                in (
                    "PARSER_TIMEOUT",
                    "PARSER_FAILED",
                    "REPORT_ARTIFACT_INVALID",
                    "REPORT_PROCESS_UNAVAILABLE",
                )
                and current["attempts"] < settings.max_attempts
            )
            db.execute(
                "UPDATE reports SET status=?,reason_code=?,finished_at=?,lease_token=NULL,lease_until=NULL WHERE report_id=?",
                ("QUEUED" if retry else "ERROR", error, None if retry else time.time(), row["report_id"]),
            )
        else:
            db.execute(
                "UPDATE reports SET status='READY',pdf=?,json_artifact=?,receipt=?,pdf_sha256=?,json_sha256=?,finished_at=?,lease_token=NULL,lease_until=NULL,reason_code=NULL "
                "WHERE report_id=?",
                (pdf, snapshot_bytes, receipt, pdf_sha, json_sha, time.time(), row["report_id"]),
            )
        db.execute(
            "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
            (
                row["report_id"],
                "REPORT_RETRY" if error and retry else "REPORT_ERROR" if error else "REPORT_READY",
                time.time(),
            ),
        )
    return True
