"""Revocable local browser sessions bound to an existing owner key."""

import secrets
import time

from fastapi import APIRouter, Request, Response

from .errors import DomainError
from .evidence import token_digest
from .workspace_contracts import OwnerInfo, SessionInfo

COOKIE = "originscope_session"
ORIGINS = {"http://127.0.0.1:3000", "http://localhost:3000"}
IDLE_SECONDS = 30 * 60
LIFETIME_SECONDS = 8 * 60 * 60


def owner_for_session(db, token):
    now = time.time()
    row = db.execute(
        "SELECT o.owner_id,o.label,k.expires_at AS key_expires_at,s.expires_at AS session_expires_at,"
        "s.csrf_token,s.last_seen FROM workspace_sessions s JOIN owner_keys k ON k.token_hash=s.owner_key_hash "
        "JOIN owners o ON o.owner_id=k.owner_id WHERE s.session_hash=? AND s.expires_at>? "
        "AND s.last_seen>? AND k.revoked=0 AND k.expires_at>?",
        (token_digest(token), now, now - IDLE_SECONDS, now),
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
            401, "SESSION_EXPIRED", "Unlock your workspace to continue. Your saved work is retained."
        )
    if request.method not in ("GET", "HEAD", "OPTIONS") and (
        request.headers.get("origin") not in ORIGINS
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
    )


def router(database):
    routes = APIRouter(prefix="/v1/session", tags=["local browser session"])

    @routes.post("", response_model=SessionInfo)
    def create(request: Request, response: Response):
        authorization = request.headers.get("authorization", "")
        if not authorization.startswith("Bearer "):
            raise DomainError(401, "OWNER_AUTH_REQUIRED", "Enter your local workspace key.")
        if request.headers.get("origin") and request.headers["origin"] not in ORIGINS:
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
            COOKIE, token, httponly=True, samesite="strict", max_age=max(1, int(expires_at - now)), path="/"
        )
        return info(owner)

    @routes.get("", response_model=SessionInfo)
    def read(request: Request):
        _, owner = validate_cookie(request)
        return info(owner)

    @routes.delete("", status_code=204)
    def delete(request: Request):
        token, _ = validate_cookie(request)
        with database.transaction() as db:
            db.execute("DELETE FROM workspace_sessions WHERE session_hash=?", (token_digest(token),))
        response = Response(status_code=204)
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict")
        return response

    return routes
