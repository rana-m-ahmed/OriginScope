import asyncio
import hashlib
import os
import re
import secrets
import time
from contextlib import asynccontextmanager
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from .analysis import authorize_analysis, create_analysis, get_analysis, models
from .config import Settings
from .contracts import (
    Analysis,
    AnalysisRequest,
    Evidence,
    Health,
    ModelCard,
    Problem,
    ReportInfo,
    ReportReadView,
    ReportRequest,
    UploadReceipt,
)
from .database import Database
from .errors import DomainError
from .evidence import EvidenceStore, authorize, public_evidence
from .model_registry import dinov3_qualification, qualification
from .reports import create_report, report_artifact, report_document, report_info


def bearer(request: Request, authorization: str | None = Header(default=None)) -> str:
    if authorization is None and request.cookies.get("originscope_session"):
        from .sessions import validate_cookie

        return validate_cookie(request)[0]
    if not authorization or not re.fullmatch(r"Bearer [A-Za-z0-9_-]{32,128}", authorization):
        raise DomainError(401, "AUTH_REQUIRED", "A valid evidence access token is required.")
    return authorization[7:]


def idempotency(idempotency_key: str | None = Header(default=None)) -> str | None:
    if idempotency_key is not None and not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", idempotency_key):
        raise DomainError(
            422, "INVALID_IDEMPOTENCY_KEY", "Use 8–128 letters, digits, underscores or hyphens."
        )
    return idempotency_key


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    database = Database(settings.data_dir)
    store = EvidenceStore(settings, database)

    @asynccontextmanager
    async def lifespan(app):
        from .sessions import cleanup_expired_temporary

        cleanup_expired_temporary(database)
        await asyncio.to_thread(store.reconcile)
        yield

    app = FastAPI(
        title="OriginScope",
        version="0.1.0",
        lifespan=lifespan,
        responses={401: {"model": Problem}, 404: {"model": Problem}, 422: {"model": Problem}},
    )
    app.state.database, app.state.store, app.state.settings = database, store, settings
    from .sessions import COOKIE, owner_for_session
    from .sessions import router as session_router

    app.include_router(session_router(database, store))
    app.add_middleware(
        CORSMiddleware,
        allow_origins=sorted(settings.browser_origins),
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
        expose_headers=["X-Trace-ID", "X-Artifact-SHA256"],
    )

    @app.middleware("http")
    async def safety_headers(request, call_next):
        request.state.trace_id = str(uuid4())
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001 -- last boundary must not disclose private parser paths or data
            response = JSONResponse(
                status_code=500,
                content=Problem(
                    code="INTERNAL_ERROR",
                    message="An internal operation failed.",
                    trace_id=request.state.trace_id,
                ).model_dump(),
            )
        response.headers.update(
            {
                "X-Trace-ID": request.state.trace_id,
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Referrer-Policy": "no-referrer",
            }
        )
        return response

    @app.exception_handler(DomainError)
    async def domain_error(request, error):
        return JSONResponse(
            status_code=error.status,
            content=Problem(
                code=error.code,
                message=error.message,
                retryable=error.retryable,
                trace_id=request.state.trace_id,
            ).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, error):
        return JSONResponse(
            status_code=422,
            content=Problem(
                code="INVALID_REQUEST",
                message="Request fields do not match the API contract.",
                trace_id=request.state.trace_id,
            ).model_dump(),
        )

    @app.exception_handler(HTTPException)
    async def http_error(request, error):
        return JSONResponse(
            status_code=error.status_code,
            content=Problem(
                code="HTTP_ERROR",
                message="The requested resource or method is unavailable.",
                trace_id=request.state.trace_id,
            ).model_dump(),
        )

    @app.get("/health/live", response_model=Health)
    def live():
        return Health(status="LIVE", storage="not_checked", worker="not_checked", model="not_checked")

    @app.get("/health/ready", response_model=Health)
    def ready(response: Response):
        with database.connect() as db:
            latest = db.execute("SELECT max(seen_at) FROM worker_heartbeats").fetchone()[0]
        worker_ok = latest is not None and latest > time.time() - 30
        if not worker_ok:
            response.status_code = 503
        return Health(
            status="READY_PARTIAL" if worker_ok else "NOT_READY",
            storage="SQLITE_READY",
            worker="LIVE" if worker_ok else "NO_RECENT_HEARTBEAT",
            model=(
                "QUALIFIED_LOCAL_ASSET"
                if (qualification(settings) or dinov3_qualification(settings))
                else "NOT_QUALIFIED"
            ),
        )

    @app.post(
        "/v1/evidence",
        response_model=UploadReceipt,
        status_code=201,
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {
                    media: {"schema": {"type": "string", "format": "binary"}}
                    for media in ("image/jpeg", "image/png", "image/webp", "application/octet-stream")
                },
            }
        },
    )
    async def upload(request: Request, key: str | None = Depends(idempotency)):
        # Raw binary streaming avoids accepting an unbounded multipart spool before our byte cap.
        token = (
            bearer(request, request.headers.get("authorization"))
            if request.headers.get("authorization")
            else secrets.token_urlsafe(32)
        )
        temporary_expiry = None
        temporary_owner_id = None
        session_cookie = request.cookies.get(COOKIE)
        if session_cookie:
            with database.connect() as db:
                session = owner_for_session(db, session_cookie)
            if session and session["workspace_kind"] == "TEMPORARY":
                temporary_expiry = session["temporary_expires_at"]
                temporary_owner_id = session["owner_id"]
        with database.connect() as db:
            from .evidence import token_digest

            if db.execute(
                "SELECT 1 FROM owner_keys WHERE token_hash=? UNION ALL SELECT 1 FROM workspace_sessions WHERE session_hash=?",
                (token_digest(token), token_digest(token)),
            ).fetchone():
                raise DomainError(
                    400,
                    "TOKEN_SCOPE_MISMATCH",
                    "Use a separate per-image token for upload, then attach with your owner key.",
                )
        media = request.headers.get("content-type", "application/octet-stream").split(";")[0]
        if media not in ("image/jpeg", "image/png", "image/webp", "application/octet-stream"):
            raise DomainError(
                415, "UNSUPPORTED_MEDIA_TYPE", "Send JPEG, PNG or WebP bytes as the request body."
            )
        length = request.headers.get("content-length")
        if length and (not length.isdigit() or int(length) > settings.max_bytes):
            raise DomainError(413, "BYTE_LIMIT", "The image exceeds the upload byte limit.")
        temp = store.root / "quarantine" / uuid4().hex
        digest, size = hashlib.sha256(), 0
        try:
            with temp.open("xb") as handle:
                async with asyncio.timeout(60):
                    async for chunk in request.stream():
                        size += len(chunk)
                        if size > settings.max_bytes:
                            raise DomainError(413, "BYTE_LIMIT", "The image exceeds the upload byte limit.")
                        digest.update(chunk)
                        handle.write(chunk)
                handle.flush()
                os.fsync(handle.fileno())
            return await asyncio.to_thread(
                store.finalize,
                temp,
                digest.hexdigest(),
                size,
                media,
                token,
                key,
                max_expires_at=temporary_expiry,
                temporary_owner_id=temporary_owner_id,
            )
        except TimeoutError as exc:
            raise DomainError(408, "UPLOAD_TIMEOUT", "Upload exceeded its time budget.", True) from exc
        finally:
            temp.unlink(missing_ok=True)

    @app.get("/v1/evidence/{evidence_id}", response_model=Evidence)
    def details(evidence_id: str, token: str = Depends(bearer)):
        with database.connect() as db:
            return public_evidence(authorize(db, evidence_id, token))

    @app.get("/v1/evidence/{evidence_id}/preview", responses={200: {"content": {"image/jpeg": {}}}})
    def preview(evidence_id: str, token: str = Depends(bearer)):
        with database.transaction() as db:
            row = authorize(db, evidence_id, token)
            try:
                payload = store.preview(evidence_id).read_bytes()
            except OSError as exc:
                raise DomainError(409, "PREVIEW_UNAVAILABLE", "The stored preview is unavailable.") from exc
            if hashlib.sha256(payload).hexdigest() != row["preview_sha256"]:
                raise DomainError(
                    409, "PREVIEW_CHECKSUM_MISMATCH", "The stored preview failed its integrity check."
                )
            return Response(
                payload, media_type="image/jpeg", headers={"X-Artifact-SHA256": row["preview_sha256"]}
            )

    @app.get(
        "/v1/evidence/{evidence_id}/content", responses={200: {"content": {"application/octet-stream": {}}}}
    )
    def content(evidence_id: str, token: str = Depends(bearer)):
        with database.transaction() as db:
            row = authorize(db, evidence_id, token)
            try:
                payload = store.original(row["sha256"]).read_bytes()
            except OSError as exc:
                raise DomainError(409, "ORIGINAL_UNAVAILABLE", "The stored original is unavailable.") from exc
            if hashlib.sha256(payload).hexdigest() != row["sha256"]:
                raise DomainError(409, "CHECKSUM_MISMATCH", "The stored original failed its integrity check.")
            db.execute(
                "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
                (evidence_id, "ORIGINAL_DOWNLOADED", time.time()),
            )
        return Response(
            payload,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": 'attachment; filename="original-image"',
                "X-Artifact-SHA256": row["sha256"],
            },
        )

    @app.delete("/v1/evidence/{evidence_id}", status_code=204)
    def delete(evidence_id: str, token: str = Depends(bearer)):
        store.delete(evidence_id, token)
        return Response(status_code=204)

    @app.post("/v1/analyses", response_model=Analysis, status_code=202)
    def start(body: AnalysisRequest, token: str = Depends(bearer), key: str | None = Depends(idempotency)):
        run_id = create_analysis(database, settings, body.evidence_id, token, key, body.mode)
        return get_analysis(database, run_id, token)

    @app.get("/v1/analyses/{analysis_id}", response_model=Analysis)
    def analysis(analysis_id: str, token: str = Depends(bearer)):
        return get_analysis(database, analysis_id, token)

    @app.post("/v1/analyses/{analysis_id}/cancel", response_model=Analysis)
    def cancel(analysis_id: str, token: str = Depends(bearer)):
        from services.worker.pipeline import Worker

        with database.transaction() as db:
            row = authorize_analysis(db, analysis_id, token)
            if row["status"] in ("QUEUED", "RUNNING"):
                db.execute("UPDATE analyses SET cancel_requested=1 WHERE analysis_id=?", (analysis_id,))
                if row["status"] == "QUEUED":
                    Worker.cancel(db, analysis_id)
        return get_analysis(database, analysis_id, token)

    @app.get("/v1/analyses/{analysis_id}/export", response_model=Analysis)
    def export(analysis_id: str, token: str = Depends(bearer)):
        snapshot = get_analysis(database, analysis_id, token)
        if snapshot.status in ("QUEUED", "RUNNING"):
            raise DomainError(409, "ANALYSIS_NOT_FINAL", "Wait for a terminal analysis state before export.")
        payload = snapshot.model_dump_json(indent=2).encode()
        return Response(
            payload,
            media_type="application/json",
            headers={
                "Content-Disposition": 'attachment; filename="analysis.json"',
                "X-Artifact-SHA256": hashlib.sha256(payload).hexdigest(),
            },
        )

    @app.get("/v1/models", response_model=list[ModelCard])
    def registry():
        return models(settings)

    @app.post("/v1/reports", response_model=ReportInfo, status_code=202)
    def queue_report(
        body: ReportRequest, token: str = Depends(bearer), key: str | None = Depends(idempotency)
    ):
        report_id = create_report(
            database,
            settings,
            body.analysis_id,
            token,
            key,
            body.reviewer_note,
            body.case_id,
            body.include_case_notes,
        )
        return report_info(database, report_id, token)

    @app.get("/v1/reports/{report_id}", response_model=ReportInfo)
    def get_report(report_id: str, token: str = Depends(bearer)):
        return report_info(database, report_id, token)

    @app.get("/v1/reports/{report_id}/document", response_model=ReportReadView)
    def read_report(report_id: str, token: str = Depends(bearer)):
        return report_document(database, report_id, token)

    @app.get("/v1/reports/{report_id}/{kind}")
    def download_report(
        report_id: str, kind: Literal["pdf", "json", "receipt", "bundle"], token: str = Depends(bearer)
    ):
        payload, media, filename = report_artifact(database, report_id, token, kind)
        return Response(
            payload,
            media_type=media,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "X-Artifact-SHA256": hashlib.sha256(payload).hexdigest(),
            },
        )

    from .case_routes import router as case_router

    app.include_router(case_router(database, store, bearer, idempotency))
    from .benchmark_routes import router as benchmark_router

    app.include_router(benchmark_router(database, settings, store, bearer, idempotency))
    if settings.gateway_secret:
        from .gateway import TrustedGateway

        app.add_middleware(TrustedGateway, secret=settings.gateway_secret)
    return app


app = create_app()
