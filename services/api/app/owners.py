"""Local private-demo identities, created only by local administrative code, not anonymous HTTP signup."""

import secrets
import time
from uuid import uuid4

from .errors import DomainError
from .evidence import token_digest
from .workspace_contracts import OwnerInfo


def create_owner(database, label: str, *, days: int = 30) -> tuple[OwnerInfo, str]:
    if not label.strip() or len(label) > 80 or not 1 <= days <= 90:
        raise ValueError("Owner label/expiry is outside the local-demo bounds")
    owner_id, token, now = str(uuid4()), secrets.token_urlsafe(32), time.time()
    expires = now + days * 86400
    with database.transaction() as db:
        db.execute("INSERT INTO owners VALUES (?,?,?)", (owner_id, label, now))
        db.execute("INSERT INTO owner_keys VALUES (?,?,?,?,0)", (token_digest(token), owner_id, now, expires))
    return OwnerInfo(owner_id=owner_id, label=label, key_expires_at=expires), token


def owner_for_token(db, token: str):
    row = db.execute(
        "SELECT o.owner_id,o.label,k.expires_at AS key_expires_at FROM owners o JOIN owner_keys k USING(owner_id) "
        "WHERE k.token_hash=? AND k.revoked=0 AND k.expires_at>?",
        (token_digest(token), time.time()),
    ).fetchone()
    if row:
        return row
    from .sessions import owner_for_session

    session = owner_for_session(db, token)
    return {key: session[key] for key in ("owner_id", "label", "key_expires_at")} if session else None


def authenticate(database, token: str) -> OwnerInfo:
    with database.connect() as db:
        row = owner_for_token(db, token)
    if not row:
        raise DomainError(401, "OWNER_AUTH_REQUIRED", "A valid local private-workspace key is required.")
    return OwnerInfo(**dict(row))


def require_owner(db, owner_id: str):
    if not db.execute(
        "SELECT 1 FROM owner_keys WHERE owner_id=? AND revoked=0 AND expires_at>?", (owner_id, time.time())
    ).fetchone():
        raise DomainError(
            401, "OWNER_AUTH_EXPIRED", "The private workspace is unavailable or access has expired."
        )
