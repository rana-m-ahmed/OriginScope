"""Immutable versioned report snapshots and capability-authorized artifacts."""

import hashlib
import io
import json
import time
import zipfile
from uuid import uuid4

from .analysis import authorize_analysis, get_analysis
from .contracts import ReportInfo
from .errors import DomainError


def create_report(
    database, settings, analysis_id: str, token: str, key: str | None, reviewer_note: str = ""
) -> str:
    analysis = get_analysis(database, analysis_id, token)
    if analysis.status in ("QUEUED", "RUNNING"):
        raise DomainError(409, "ANALYSIS_NOT_FINAL", "A report requires a terminal analysis revision.")
    ids = {f.finding_id for f in analysis.findings}
    if any(not c.finding_ids or not set(c.finding_ids) <= ids for c in analysis.assessment.claims):
        raise DomainError(409, "UNRESOLVED_CLAIM", "A report claim does not resolve to completed evidence.")
    with database.transaction() as db:
        authorize_analysis(db, analysis_id, token)
        if key:
            existing = db.execute(
                "SELECT report_id FROM reports WHERE analysis_id=? AND idempotency_key=?", (analysis_id, key)
            ).fetchone()
            if existing:
                previous = json.loads(
                    db.execute("SELECT snapshot FROM reports WHERE report_id=?", (existing[0],)).fetchone()[0]
                )
                if previous.get("reviewer_note", "") != reviewer_note:
                    raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different reviewer note.")
                return existing[0]
        if (
            db.execute("SELECT count(*) FROM reports WHERE status IN ('QUEUED','RUNNING')").fetchone()[0]
            >= settings.max_pending_jobs
        ):
            raise DomainError(429, "QUEUE_FULL", "The report queue is full.", True)
        report_id, created = str(uuid4()), time.time()
        version = db.execute(
            "SELECT coalesce(max(version),0)+1 FROM reports WHERE analysis_id=?", (analysis_id,)
        ).fetchone()[0]
        config = json.loads(
            db.execute("SELECT payload FROM analysis_configs WHERE analysis_id=?", (analysis_id,)).fetchone()[
                0
            ]
        )
        # Omit internal paths and PEM bodies; retain public identities and policy hashes.
        if config.get("forensics", {}).get("c2pa"):
            config["forensics"]["c2pa"].pop("settings", None)
        snapshot = json.dumps(
            {
                "schema_version": "report-v2",
                "report_id": report_id,
                "version": version,
                "created_at": created,
                "analysis": analysis.model_dump(),
                "review": analysis.assessment.review.model_dump() if analysis.assessment.review else None,
                "reviewer_note": reviewer_note,
                "configuration": config,
                "privacy": "Raw original image, access tokens and location metadata are excluded.",
            },
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
        digest = hashlib.sha256(snapshot).hexdigest()
        db.execute(
            "INSERT INTO reports(report_id,analysis_id,version,status,created_at,snapshot_sha256,snapshot,idempotency_key) "
            "VALUES (?,?,?,'QUEUED',?,?,?,?)",
            (report_id, analysis_id, version, created, digest, snapshot, key),
        )
        db.execute(
            "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
            (report_id, "REPORT_QUEUED", created),
        )
    return report_id


def authorized_report(db, report_id: str, token: str):
    row = db.execute("SELECT * FROM reports WHERE report_id=?", (report_id,)).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Report is unavailable.")
    authorize_analysis(db, row["analysis_id"], token)
    return row


def report_info(database, report_id: str, token: str) -> ReportInfo:
    with database.connect() as db:
        return ReportInfo(**dict(authorized_report(db, report_id, token)))


def report_artifact(database, report_id: str, token: str, kind: str) -> tuple[bytes, str, str]:
    with database.connect() as db:
        row = authorized_report(db, report_id, token)
        if row["status"] != "READY":
            raise DomainError(409, "REPORT_NOT_READY", "Report generation has not completed.")
        if kind == "pdf":
            return bytes(row["pdf"]), "application/pdf", "report.pdf"
        if kind == "json":
            return bytes(row["json_artifact"]), "application/json", "report.json"
        if kind == "receipt":
            return bytes(row["receipt"]), "application/json", "receipt.json"
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, content in (
                ("report.pdf", row["pdf"]),
                ("report.json", row["json_artifact"]),
                ("receipt.json", row["receipt"]),
            ):
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, content)
        return stream.getvalue(), "application/zip", "reviewer-bundle.zip"
