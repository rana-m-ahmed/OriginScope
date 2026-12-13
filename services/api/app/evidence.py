import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

from .config import Settings
from .database import Database
from .errors import DomainError


def digest_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def token_digest(token: str) -> str:
    return digest_bytes(token.encode())


def authorize(db, evidence_id: str, token: str, *, allow_owner: bool = True):
    row = db.execute("SELECT * FROM evidence WHERE evidence_id=?", (evidence_id,)).fetchone()
    if (
        row is not None
        and row["expires_at"] > time.time()
        and secrets.compare_digest(row["token_hash"], token_digest(token))
    ):
        return row
    if allow_owner:
        from .owners import owner_for_token

        owner = owner_for_token(db, token)
        if owner:
            return authorize_owner_evidence(db, evidence_id, owner["owner_id"])
    raise DomainError(404, "NOT_FOUND", "Evidence is unavailable or access has expired.")


def authorize_owner_evidence(db, evidence_id: str, owner_id: str):
    from .owners import require_owner

    require_owner(db, owner_id)
    now = time.time()
    row = db.execute(
        "SELECT * FROM evidence WHERE evidence_id=? AND retention_until>?", (evidence_id, now)
    ).fetchone()
    case_grant = db.execute(
        "SELECT 1 FROM case_evidence e JOIN cases c USING(case_id) WHERE e.evidence_id=? AND c.owner_id=? AND e.retain_until>?",
        (evidence_id, owner_id, now),
    ).fetchone()
    dataset_grant = db.execute(
        "SELECT 1 FROM dataset_evidence e JOIN benchmark_datasets d USING(dataset_id) WHERE e.evidence_id=? AND d.owner_id=? AND e.retain_until>?",
        (evidence_id, owner_id, now),
    ).fetchone()
    if row and (case_grant or dataset_grant):
        return row
    raise DomainError(404, "NOT_FOUND", "Evidence is unavailable or access has expired.")


def public_evidence(row) -> dict:
    return {
        key: row[key]
        for key in (
            "evidence_id",
            "sha256",
            "size",
            "media_type",
            "width",
            "height",
            "preview_sha256",
            "created_at",
            "expires_at",
        )
    }


class EvidenceStore:
    def __init__(self, settings: Settings, database: Database):
        self.settings, self.database = settings, database
        self.root = settings.data_dir
        for name in ("quarantine", "originals", "previews"):
            (self.root / name).mkdir(parents=True, exist_ok=True)

    def original(self, digest: str) -> Path:
        return self.root / "originals" / digest

    def preview(self, evidence_id: str) -> Path:
        return self.root / "previews" / f"{evidence_id}.jpg"

    def finalize(
        self,
        temporary: Path,
        digest: str,
        size: int,
        media_type: str,
        token: str,
        key: str | None,
        *,
        max_expires_at: float | None = None,
        temporary_owner_id: str | None = None,
    ) -> dict:
        preview_temp = self.root / "quarantine" / f"{uuid4().hex}.preview"
        try:
            try:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "services.api.app.imaging",
                        str(temporary),
                        str(preview_temp),
                        str(self.settings.max_pixels),
                        str(self.settings.max_dimension),
                    ],
                    capture_output=True,
                    timeout=25,
                    shell=False,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                raise DomainError(422, "DECODE_TIMEOUT", "Image decoding exceeded its time budget.") from exc
            if result.returncode != 0:
                code = "INVALID_IMAGE"
                try:
                    code = json.loads(result.stdout)["error"]
                except (ValueError, KeyError):
                    pass
                if code not in {
                    "INVALID_IMAGE",
                    "PIXEL_LIMIT",
                    "UNSUPPORTED_CONTAINER",
                    "ANIMATED_IMAGE_UNSUPPORTED",
                }:
                    code = "INVALID_IMAGE"
                raise DomainError(
                    422, code, "The image cannot be safely decoded under the configured limits."
                )
            facts = json.loads(result.stdout)
            if media_type not in (facts["media_type"], "application/octet-stream"):
                raise DomainError(
                    415, "MEDIA_TYPE_MISMATCH", "Declared media type differs from decoded bytes."
                )
            now, evidence_id = time.time(), str(uuid4())
            expires = now + self.settings.token_hours * 3600
            if max_expires_at is not None:
                expires = min(expires, max_expires_at)
            if expires <= now:
                raise DomainError(
                    401, "TEMPORARY_WORKSPACE_EXPIRED", "The temporary workspace has expired."
                )
            preview_digest = digest_bytes(preview_temp.read_bytes())
            with self.database.transaction() as db:
                if temporary_owner_id and not db.execute(
                    "SELECT 1 FROM temporary_workspaces WHERE owner_id=? AND expires_at>?",
                    (temporary_owner_id, now),
                ).fetchone():
                    raise DomainError(
                        401, "TEMPORARY_WORKSPACE_EXPIRED", "The temporary workspace has expired."
                    )
                if key:
                    existing = db.execute(
                        "SELECT * FROM evidence WHERE token_hash=? AND upload_key=?",
                        (token_digest(token), key),
                    ).fetchone()
                    if existing:
                        authorize(db, existing["evidence_id"], token)
                        if existing["sha256"] != digest:
                            raise DomainError(
                                409, "IDEMPOTENCY_CONFLICT", "Retry key has a different payload."
                            )
                        return {**public_evidence(existing), "access_token": token}
                target = self.original(digest)
                if target.exists():
                    with target.open("rb") as handle:
                        if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                            raise DomainError(
                                500, "CHECKSUM_MISMATCH", "Stored object integrity check failed."
                            )
                if not target.exists():
                    os.replace(temporary, target)
                os.replace(preview_temp, self.preview(evidence_id))
                db.execute(
                    "INSERT INTO stored_objects VALUES (?,?,1) ON CONFLICT(sha256) "
                    "DO UPDATE SET ref_count=ref_count+1",
                    (digest, size),
                )
                db.execute(
                    "INSERT INTO evidence(evidence_id,sha256,size,media_type,width,height,preview_sha256,token_hash,created_at,expires_at,upload_key,retention_until) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        evidence_id,
                        digest,
                        size,
                        facts["media_type"],
                        facts["width"],
                        facts["height"],
                        preview_digest,
                        token_digest(token),
                        now,
                        expires,
                        key,
                        expires,
                    ),
                )
                if temporary_owner_id:
                    db.execute(
                        "INSERT INTO temporary_evidence VALUES (?,?)",
                        (temporary_owner_id, evidence_id),
                    )
                db.execute(
                    "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
                    (evidence_id, "EVIDENCE_ACCEPTED", now),
                )
                row = db.execute("SELECT * FROM evidence WHERE evidence_id=?", (evidence_id,)).fetchone()
                return {**public_evidence(row), "access_token": token}
        finally:
            temporary.unlink(missing_ok=True)
            preview_temp.unlink(missing_ok=True)

    def reconcile(self, *, expire: bool = True):
        """Exclusive DB lock also fences finalization; delete only objects with no live references."""
        with self.database.transaction() as db:
            if expire:
                from .cases import recalculate_retention

                recalculate_retention(db)
                expired = db.execute(
                    "SELECT evidence_id,sha256 FROM evidence WHERE retention_until<=?", (time.time(),)
                )
                for row in expired.fetchall():
                    db.execute("DELETE FROM evidence WHERE evidence_id=?", (row["evidence_id"],))
                    db.execute(
                        "UPDATE stored_objects SET ref_count=ref_count-1 WHERE sha256=?", (row["sha256"],)
                    )
            db.execute("DELETE FROM stored_objects WHERE ref_count=0")
            live = {r[0] for r in db.execute("SELECT sha256 FROM stored_objects")}
            previews = {f"{r[0]}.jpg" for r in db.execute("SELECT evidence_id FROM evidence")}
            for path in (self.root / "originals").iterdir():
                if path.name not in live:
                    path.unlink(missing_ok=True)
            for path in (self.root / "previews").iterdir():
                if path.name not in previews:
                    path.unlink(missing_ok=True)
            for path in (self.root / "quarantine").iterdir():
                if path.stat().st_mtime < time.time() - 3600:
                    path.unlink(missing_ok=True)

    def delete(self, evidence_id: str, token: str):
        with self.database.transaction() as db:
            row = authorize(db, evidence_id, token)
            db.execute("DELETE FROM evidence WHERE evidence_id=?", (evidence_id,))
            db.execute("UPDATE stored_objects SET ref_count=ref_count-1 WHERE sha256=?", (row["sha256"],))
            db.execute(
                "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
                (evidence_id, "EVIDENCE_DELETED", time.time()),
            )
        self.reconcile()
