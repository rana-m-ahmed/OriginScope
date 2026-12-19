"""Revocable local browser sessions and time-bounded temporary workspaces."""

import secrets
import time
from uuid import uuid4

from fastapi import APIRouter, Request, Response

from .errors import DomainError
from .evidence import token_digest
from .workspace_contracts import OwnerInfo, SessionInfo

COOKIE = "originscope_session"
IDLE_SECONDS = 30 * 60
LIFETIME_SECONDS = 8 * 60 * 60
TEMPORARY_LIFETIME_SECONDS = 24 * 60 * 60
MAX_TEMPORARY_WORKSPACES = 100


def owner_for_session(db, token):
    now = time.time()
    row = db.execute(
        "SELECT o.owner_id,o.label,k.expires_at AS key_expires_at,s.expires_at AS session_expires_at,"
        "s.csrf_token,s.last_seen,tw.expires_at AS temporary_expires_at,"
        "CASE WHEN tw.owner_id IS NULL THEN 'OWNER' ELSE 'TEMPORARY' END AS workspace_kind "
        "FROM workspace_sessions s JOIN owner_keys k ON k.token_hash=s.owner_key_hash "
        "JOIN owners o ON o.owner_id=k.owner_id LEFT JOIN temporary_workspaces tw ON tw.owner_id=o.owner_id "
        "WHERE s.session_hash=? AND s.expires_at>? AND (tw.owner_id IS NULL OR tw.expires_at>?) "
        "AND (tw.owner_id IS NOT NULL OR s.last_seen>?) AND k.revoked=0 AND k.expires_at>?",
        (token_digest(token), now, now, now - IDLE_SECONDS, now),
    ).fetchone()
    if row and row["last_seen"] < now - 60:
        db.execute(
            "UPDATE workspace_sessions SET last_seen=? WHERE session_hash=?", (now, token_digest(token))
        )
    return row


def validate_cookie(request):
    token = request.cookies.get(COOKIE, "")
    with request.app.state.database.connect() as db:
        owner = owner_for_session(db, token) if token else None
    if not owner:
        raise DomainError(
            401,
            "SESSION_EXPIRED",
            "Start a new temporary workspace or unlock a private workspace to continue.",
        )
    if request.method not in ("GET", "HEAD", "OPTIONS") and (
        request.headers.get("origin") not in request.app.state.settings.browser_origins
        or not secrets.compare_digest(request.headers.get("x-csrf-token", ""), owner["csrf_token"])
    ):
        raise DomainError(
            403, "SESSION_REQUEST_REFUSED", "Refresh this page and retry from your local workspace."
        )
    return token, owner


def info(owner):
    return SessionInfo(
        owner=OwnerInfo(**{key: owner[key] for key in ("owner_id", "label", "key_expires_at")}),
        expires_at=owner["session_expires_at"],
        csrf_token=owner["csrf_token"],
        kind=owner["workspace_kind"],
    )


def cleanup_expired_temporary(database):
    now = time.time()
    with database.transaction() as db:
        expired = [
            row[0]
            for row in db.execute("SELECT owner_id FROM temporary_workspaces WHERE expires_at<=?", (now,))
        ]
        if not expired:
            return False
        for owner_id in expired:
            end_temporary_owner(db, owner_id, now)
    return True


def end_temporary_owner(db, owner_id, now=None):
    now = time.time() if now is None else now
    db.execute(
        "UPDATE evidence SET expires_at=min(expires_at,?) WHERE evidence_id IN "
        "(SELECT evidence_id FROM temporary_evidence WHERE owner_id=?)",
        (now, owner_id),
    )
    db.execute("DELETE FROM owners WHERE owner_id=?", (owner_id,))
    from .cases import recalculate_retention

    recalculate_retention(db)


def router(database, store):
    routes = APIRouter(prefix="/v1/session", tags=["local browser session"])

    @routes.post("", response_model=SessionInfo)
    def create(request: Request, response: Response):
        authorization = request.headers.get("authorization", "")
        if not authorization.startswith("Bearer "):
            raise DomainError(401, "OWNER_AUTH_REQUIRED", "Enter your local workspace key.")
        if request.headers.get("origin") and request.headers["origin"] not in request.app.state.settings.browser_origins:
            raise DomainError(
                403, "SESSION_REQUEST_REFUSED", "Open the workspace from the local application."
            )
        now = time.time()
        with database.transaction() as db:
            key_hash = token_digest(authorization[7:])
            owner = db.execute(
                "SELECT expires_at FROM owner_keys WHERE token_hash=? AND revoked=0 AND expires_at>?",
                (key_hash, now),
            ).fetchone()
            if not owner:
                raise DomainError(401, "OWNER_AUTH_REQUIRED", "This workspace key is invalid or expired.")
            db.execute(
                "DELETE FROM workspace_sessions WHERE expires_at<? OR last_seen<?", (now, now - IDLE_SECONDS)
            )
            previous = request.cookies.get(COOKIE)
            if previous:
                db.execute("DELETE FROM workspace_sessions WHERE session_hash=?", (token_digest(previous),))
            token = secrets.token_urlsafe(32)
            expires_at = min(now + LIFETIME_SECONDS, owner["expires_at"])
            db.execute(
                "INSERT INTO workspace_sessions VALUES (?,?,?,?,?,?)",
                (token_digest(token), key_hash, secrets.token_urlsafe(32), now, expires_at, now),
            )
            owner = owner_for_session(db, token)
        response.set_cookie(
            COOKIE, token, httponly=True, samesite="strict", secure=request.app.state.settings.secure_session,
            max_age=max(1, int(expires_at - now)), path="/"
        )
        return info(owner)

    @routes.post("/temporary", response_model=SessionInfo, status_code=201)
    def create_temporary(request: Request, response: Response):
        if request.headers.get("origin") not in request.app.state.settings.browser_origins:
            raise DomainError(
                403, "SESSION_REQUEST_REFUSED", "Open the workspace from the local application."
            )
        expired = cleanup_expired_temporary(database)
        if expired:
            store.reconcile()
        now = time.time()
        owner_id = str(uuid4())
        owner_key = secrets.token_urlsafe(32)
        key_hash = token_digest(owner_key)
        token = secrets.token_urlsafe(32)
        expires_at = now + TEMPORARY_LIFETIME_SECONDS
        with database.transaction() as db:
            active = db.execute(
                "SELECT count(*) FROM temporary_workspaces WHERE expires_at>?", (now,)
            ).fetchone()[0]
            if active >= MAX_TEMPORARY_WORKSPACES:
                raise DomainError(
                    429, "TEMPORARY_WORKSPACE_LIMIT", "Too many temporary workspaces are active. Try again later."
                )
            previous = request.cookies.get(COOKIE)
            if previous:
                db.execute("DELETE FROM workspace_sessions WHERE session_hash=?", (token_digest(previous),))
            db.execute("INSERT INTO owners VALUES (?,?,?)", (owner_id, "Temporary workspace", now))
            db.execute(
                "INSERT INTO owner_keys VALUES (?,?,?,?,0)",
                (key_hash, owner_id, now, expires_at),
            )
            db.execute("INSERT INTO temporary_workspaces VALUES (?,?)", (owner_id, expires_at))
            csrf_token = secrets.token_urlsafe(32)
            db.execute(
                "INSERT INTO workspace_sessions VALUES (?,?,?,?,?,?)",
                (token_digest(token), key_hash, csrf_token, now, expires_at, now),
            )
            owner = owner_for_session(db, token)
        response.set_cookie(
            COOKIE, token, httponly=True, samesite="strict", secure=request.app.state.settings.secure_session,
            max_age=TEMPORARY_LIFETIME_SECONDS, path="/",
        )
        return info(owner)

    @routes.get("", response_model=SessionInfo)
    def read(request: Request):
        _, owner = validate_cookie(request)
        return info(owner)

    @routes.delete("", status_code=204)
    def delete(request: Request):
        token, _ = validate_cookie(request)
        temporary = False
        with database.transaction() as db:
            owner = owner_for_session(db, token)
            if owner and owner["workspace_kind"] == "TEMPORARY":
                temporary = True
                end_temporary_owner(db, owner["owner_id"])
            else:
                db.execute("DELETE FROM workspace_sessions WHERE session_hash=?", (token_digest(token),))
        response = Response(status_code=204)
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict", secure=request.app.state.settings.secure_session)
        if temporary:
            store.reconcile()
        return response

    return routes
