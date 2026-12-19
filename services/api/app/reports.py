"""Immutable versioned report snapshots and capability-authorized artifacts."""

import base64
import hashlib
import io
import json
import time
import zipfile
from uuid import uuid4

from .analysis import authorize_analysis, get_analysis
from .contracts import ReportInfo, ReportReadView
from .errors import DomainError
from .report_document import build_document, snapshot_document
from .report_validation import render_request, validate_links


def create_report(
    database,
    settings,
    analysis_id: str,
    token: str,
    key: str | None,
    reviewer_note: str = "",
    case_id: str | None = None,
    include_case_notes: bool = False,
) -> str:
    analysis = get_analysis(database, analysis_id, token)
    if analysis.status in ("QUEUED", "RUNNING"):
        raise DomainError(409, "ANALYSIS_NOT_FINAL", "A report requires a terminal analysis revision.")
    ids = {f.finding_id for f in analysis.findings}
    if analysis.assessment.verdict and not set(analysis.assessment.verdict.finding_ids) <= ids:
        raise DomainError(409, "UNRESOLVED_VERDICT", "The verdict does not resolve to completed findings.")
    if any(not c.finding_ids or not set(c.finding_ids) <= ids for c in analysis.assessment.claims):
        raise DomainError(409, "UNRESOLVED_CLAIM", "A report claim does not resolve to completed evidence.")
    if analysis.assessment.review:
        try:
            validate_links(
                analysis.model_dump(), analysis.assessment.review.model_dump(),
                require_references=True, require_finding_identity=True,
            )
        except ValueError as exc:
            raise DomainError(
                409,
                "REPORT_EVIDENCE_LINK_INVALID",
                "A report explanation does not resolve to its evidence and references.",
            ) from exc
    with database.transaction() as db:
        authorize_analysis(db, analysis_id, token)
        case_context = None
        if case_id:
            from .cases import authorized_case
            from .owners import owner_for_token

            owner = owner_for_token(db, token)
            if not owner:
                raise DomainError(
                    401, "OWNER_AUTH_REQUIRED", "Case report context requires the private owner key."
                )
            case = authorized_case(db, case_id, owner["owner_id"])
            if not db.execute(
                "SELECT 1 FROM case_evidence WHERE case_id=? AND evidence_id=? AND retain_until>?",
                (case_id, analysis.evidence_id, time.time()),
            ).fetchone():
                raise DomainError(404, "NOT_FOUND", "The analysis evidence is not available in this case.")
            notes = []
            if include_case_notes:
                notes = [
                    dict(n)
                    for n in db.execute(
                        "SELECT n.note_id,n.revision,n.text,n.evidence_id,n.created_at FROM case_notes n WHERE case_id=? "
                        "AND (evidence_id IS NULL OR evidence_id=?) AND revision=(SELECT max(r.revision) FROM case_notes r WHERE r.note_id=n.note_id) "
                        "ORDER BY created_at DESC, rowid DESC LIMIT 50",
                        (case_id, analysis.evidence_id),
                    )
                ][::-1]  # The 50 most recent notes, presented oldest first.
            case_context = {
                "case_id": case_id,
                "title": case["title"],
                "case_version": case["version"],
                "notes": notes,
                "notes_included": include_case_notes,
                "note_scope": "At most 50 latest case-wide or selected-evidence notes; human statements, not automatic findings.",
            }
        elif include_case_notes:
            raise DomainError(422, "CASE_REQUIRED", "Select an authorized case before including its notes.")
        if key:
            existing = db.execute(
                "SELECT report_id FROM reports WHERE analysis_id=? AND idempotency_key=?", (analysis_id, key)
            ).fetchone()
            if existing:
                previous = json.loads(
                    db.execute("SELECT snapshot FROM reports WHERE report_id=?", (existing[0],)).fetchone()[0]
                )
                if (
                    previous.get("reviewer_note", "") != reviewer_note
                    or previous.get("case_id") != case_id
                    or previous.get("include_case_notes", False) != include_case_notes
                ):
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
        display_image = None
        preview = settings.data_dir / "previews" / f"{analysis.evidence_id}.jpg"
        try:
            with preview.open("rb") as source:
                raw_preview = source.read(1024 * 1024 + 1)
        except OSError as exc:
            raise DomainError(
                409,
                "REPORT_PREVIEW_UNAVAILABLE",
                "The report picture preview is unavailable; no substitute picture will be used.",
            ) from exc
        expected_preview = db.execute(
            "SELECT preview_sha256 FROM evidence WHERE evidence_id=?", (analysis.evidence_id,)
        ).fetchone()[0]
        if len(raw_preview) > 1024 * 1024 or hashlib.sha256(raw_preview).hexdigest() != expected_preview:
            raise DomainError(
                409, "REPORT_PREVIEW_INVALID", "The report preview failed its size or integrity check."
            )
        display_image = {
            "encoding": "base64-jpeg",
            "sha256": expected_preview,
            "data": base64.b64encode(raw_preview).decode("ascii"),
            "scope": "Sanitized display preview; not original analysis pixels.",
        }
        content = {
            "schema_version": "report-v14",
            "reader_policy": "investigation-reader-v10",
            "display_image": display_image,
            "report_id": report_id,
            "version": version,
            "created_at": created,
            "analysis": analysis.model_dump(),
            "review": analysis.assessment.review.model_dump() if analysis.assessment.review else None,
            "reviewer_note": reviewer_note,
            "case_id": case_id,
            "include_case_notes": include_case_notes,
            "case_context": case_context,
            "configuration": config,
            "privacy": "This report includes a sanitized picture preview. Raw originals, access tokens and GPS metadata tags are excluded. Picture content and optional human notes may still contain personal information.",
        }
        content["reader_document"] = build_document(content).model_dump()
        snapshot = json.dumps(content, sort_keys=True, ensure_ascii=False).encode()
        digest = hashlib.sha256(snapshot).hexdigest()
        try:
            render_request(snapshot, digest)
        except ValueError as exc:
            raise DomainError(
                422,
                "REPORT_INPUT_LIMIT",
                "The report snapshot exceeds the bounded rendering budget. Reduce the included notes.",
            ) from exc
        db.execute(
            "INSERT INTO reports(report_id,analysis_id,version,status,created_at,snapshot_sha256,snapshot,idempotency_key,case_id) "
            "VALUES (?,?,?,'QUEUED',?,?,?,?,?)",
            (report_id, analysis_id, version, created, digest, snapshot, key, case_id),
        )
        db.execute(
            "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
            (report_id, "REPORT_QUEUED", created),
        )
    return report_id


def authorized_report(db, report_id: str, token: str, *, artifacts: bool = False):
    columns = "report_id,analysis_id,version,status,created_at,finished_at,snapshot_sha256,pdf_sha256,json_sha256,reason_code,case_id"
    if artifacts:
        columns += ",pdf,json_artifact,receipt"
    row = db.execute(f"SELECT {columns} FROM reports WHERE report_id=?", (report_id,)).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Report is unavailable.")
    authorize_analysis(db, row["analysis_id"], token)
    if row["case_id"]:
        from .cases import authorized_case
        from .owners import owner_for_token

        owner = owner_for_token(db, token)
        if not owner:
            raise DomainError(404, "NOT_FOUND", "Case report is unavailable.")
        authorized_case(db, row["case_id"], owner["owner_id"])
    return row


def report_info(database, report_id: str, token: str) -> ReportInfo:
    with database.connect() as db:
        return ReportInfo(**dict(authorized_report(db, report_id, token)))


def report_document(database, report_id: str, token: str) -> ReportReadView:
    raw, _, _ = report_artifact(database, report_id, token, "json")
    snapshot = json.loads(raw)
    if snapshot.get("reader_policy") not in (
        "investigation-reader-v1",
        "investigation-reader-v2",
        "investigation-reader-v3",
        "investigation-reader-v4",
        "investigation-reader-v5",
        "investigation-reader-v6",
        "investigation-reader-v7",
        "investigation-reader-v8",
        "investigation-reader-v9",
        "investigation-reader-v10",
    ):
        raise DomainError(
            409,
            "LEGACY_REPORT_FORMAT",
            "This revision keeps its original PDF. Generate a new report for the interactive reader.",
        )
    try:
        document = snapshot_document(snapshot)
    except ValueError as exc:
        raise DomainError(
            409, "REPORT_DOCUMENT_INVALID", "The report document failed its evidence check."
        ) from exc
    return ReportReadView(
        case_id=snapshot.get("case_id"),
        presentation={
            "report-v10": "fieldbook",
            "report-v11": "brief",
            "report-v12": "brief",
            "report-v13": "brief",
            "report-v14": "brief",
        }.get(snapshot.get("schema_version")),
        report_id=report_id,
        version=snapshot["version"],
        created_at=snapshot["created_at"],
        original_sha256=snapshot["analysis"]["original_sha256"],
        snapshot_sha256=hashlib.sha256(raw).hexdigest(),
        document=document,
        display_image=snapshot["display_image"],
    )


def report_artifact(database, report_id: str, token: str, kind: str) -> tuple[bytes, str, str]:
    with database.connect() as db:
        row = authorized_report(db, report_id, token, artifacts=True)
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
