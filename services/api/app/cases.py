"""Owner-scoped case records; grants require the original per-evidence capability and explicit bounded retention."""

import hashlib
import json
import time
from uuid import uuid4

from .errors import DomainError
from .evidence import authorize, authorize_owner_evidence
from .owners import require_owner
from .workspace_contracts import CaseInfo, CaseNote


def authorized_case(db, case_id: str, owner_id: str):
    require_owner(db, owner_id)
    row = db.execute("SELECT * FROM cases WHERE case_id=? AND owner_id=?", (case_id, owner_id)).fetchone()
    if not row:
        raise DomainError(404, "NOT_FOUND", "Case is unavailable.")
    return row


def event(db, case_id, action, object_id=None):
    now = time.time()
    db.execute("UPDATE cases SET version=version+1,updated_at=? WHERE case_id=?", (now, case_id))
    db.execute(
        "INSERT INTO case_events(case_id,action,object_id,at) VALUES (?,?,?,?)",
        (case_id, action, object_id, now),
    )


def recalculate_retention(db):
    db.execute(
        "UPDATE evidence SET retention_until=max(expires_at,coalesce((SELECT max(retain_until) FROM case_evidence c WHERE c.evidence_id=evidence.evidence_id),0),"
        "coalesce((SELECT max(retain_until) FROM dataset_evidence d WHERE d.evidence_id=evidence.evidence_id),0))"
    )


def create_case(database, owner_id, body, key):
    payload_sha = hashlib.sha256(json.dumps(body.model_dump(), sort_keys=True).encode()).hexdigest()
    with database.transaction() as db:
        require_owner(db, owner_id)
        if key and (
            old := db.execute(
                "SELECT * FROM cases WHERE owner_id=? AND idempotency_key=?", (owner_id, key)
            ).fetchone()
        ):
            intent = db.execute(
                "SELECT payload_sha256 FROM case_creation_intents WHERE case_id=?", (old["case_id"],)
            ).fetchone()
            matches = (
                intent[0] == payload_sha
                if intent
                else (old["title"], old["description"]) == (body.title, body.description)
            )
            if not matches:
                raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different case payload.")
            return old["case_id"]
        if db.execute("SELECT count(*) FROM cases WHERE owner_id=?", (owner_id,)).fetchone()[0] >= 100:
            raise DomainError(429, "CASE_LIMIT", "Private local mode supports at most 100 cases per owner.")
        case_id, now = str(uuid4()), time.time()
        db.execute(
            "INSERT INTO cases VALUES (?,?,?,?,1,?,?,?)",
            (case_id, owner_id, body.title, body.description, now, now, key),
        )
        db.execute("INSERT INTO case_creation_intents VALUES (?,?)", (case_id, payload_sha))
        db.execute(
            "INSERT INTO case_events(case_id,action,object_id,at) VALUES (?,'CASE_CREATED',NULL,?)",
            (case_id, now),
        )
        return case_id


def get_case(database, case_id, owner_id) -> CaseInfo:
    with database.connect() as db:
        case = dict(authorized_case(db, case_id, owner_id))
        evidence = [
            dict(r)
            for r in db.execute(
                "SELECT e.evidence_id,e.sha256,e.media_type,e.width,e.height,c.retain_until FROM case_evidence c "
                "JOIN evidence e USING(evidence_id) WHERE c.case_id=? AND c.retain_until>?",
                (case_id, time.time()),
            )
        ]
        notes = [
            CaseNote(**dict(r))
            for r in db.execute(
                "SELECT n.* FROM case_notes n WHERE n.case_id=? AND n.revision=(SELECT max(n2.revision) FROM case_notes n2 WHERE n2.note_id=n.note_id) ORDER BY n.created_at",
                (case_id,),
            )
        ]
    return CaseInfo(**case, evidence=evidence, notes=notes)


def attach(database, case_id, owner_id, body, key=None):
    with database.transaction() as db:
        authorized_case(db, case_id, owner_id)
        if key:
            prior = db.execute(
                "SELECT evidence_id, retain_days FROM case_attachment_intents WHERE case_id=? AND idempotency_key=?",
                (case_id, key),
            ).fetchone()
            if prior:
                if (prior["evidence_id"], prior["retain_days"]) != (body.evidence_id, body.retain_days):
                    raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different attachment request.")
                if not db.execute(
                    "SELECT 1 FROM case_evidence WHERE case_id=? AND evidence_id=? AND retain_until>?",
                    (case_id, body.evidence_id, time.time()),
                ).fetchone():
                    raise DomainError(409, "ATTACHMENT_EXPIRED", "The original attachment no longer has live access.")
                # The grant was committed. Replaying must neither renew retention nor duplicate history.
                return
        evidence = (
            authorize(db, body.evidence_id, body.access_token.get_secret_value(), allow_owner=False)
            if body.access_token
            else authorize_owner_evidence(db, body.evidence_id, owner_id)
        )
        if (
            not db.execute(
                "SELECT 1 FROM case_evidence WHERE case_id=? AND evidence_id=?", (case_id, body.evidence_id)
            ).fetchone()
            and db.execute("SELECT count(*) FROM case_evidence WHERE case_id=?", (case_id,)).fetchone()[0]
            >= 100
        ):
            raise DomainError(429, "ATTACHMENT_LIMIT", "A local case supports at most 100 attachments.")
        until = time.time() + body.retain_days * 86400
        temporary = db.execute(
            "SELECT expires_at FROM temporary_workspaces WHERE owner_id=?", (owner_id,)
        ).fetchone()
        if temporary:
            until = min(until, temporary["expires_at"])
        db.execute(
            "INSERT INTO case_evidence VALUES (?,?,?,?) ON CONFLICT(case_id,evidence_id) DO UPDATE SET retain_until=excluded.retain_until",
            (case_id, evidence["evidence_id"], until, time.time()),
        )
        if key:
            db.execute(
                "INSERT INTO case_attachment_intents VALUES (?,?,?,?)",
                (case_id, key, evidence["evidence_id"], body.retain_days),
            )
        recalculate_retention(db)
        event(db, case_id, "EVIDENCE_ATTACHED", evidence["evidence_id"])


def add_note(database, case_id, owner_id, body, key):
    with database.transaction() as db:
        authorized_case(db, case_id, owner_id)
        if (
            body.evidence_id
            and not db.execute(
                "SELECT 1 FROM case_evidence WHERE case_id=? AND evidence_id=? AND retain_until>?",
                (case_id, body.evidence_id, time.time()),
            ).fetchone()
        ):
            raise DomainError(404, "NOT_FOUND", "Linked evidence is unavailable.")
        if key and (
            old := db.execute(
                "SELECT * FROM case_notes WHERE case_id=? AND idempotency_key=?", (case_id, key)
            ).fetchone()
        ):
            if (old["text"], old["evidence_id"]) != (body.text, body.evidence_id):
                raise DomainError(409, "IDEMPOTENCY_CONFLICT", "Retry key has a different note payload.")
            return CaseNote(**dict(old))
        if (
            db.execute(
                "SELECT count(DISTINCT note_id) FROM case_notes WHERE case_id=?", (case_id,)
            ).fetchone()[0]
            >= 100
        ):
            raise DomainError(429, "NOTE_LIMIT", "A local case supports at most 100 notes.")
        note_id, now = str(uuid4()), time.time()
        db.execute(
            "INSERT INTO case_notes VALUES (?,1,?,?,?,?,?)",
            (note_id, case_id, body.text, body.evidence_id, now, key),
        )
        event(db, case_id, "HUMAN_NOTE_ADDED", note_id)
        return CaseNote(
            note_id=note_id, revision=1, text=body.text, evidence_id=body.evidence_id, created_at=now
        )


def revise_note(database, case_id, note_id, owner_id, body):
    with database.transaction() as db:
        authorized_case(db, case_id, owner_id)
        row = db.execute(
            "SELECT * FROM case_notes WHERE case_id=? AND note_id=? ORDER BY revision DESC LIMIT 1",
            (case_id, note_id),
        ).fetchone()
        if not row:
            raise DomainError(404, "NOT_FOUND", "Note is unavailable.")
        if row["revision"] != body.expected_revision:
            raise DomainError(409, "REVISION_CONFLICT", "The note changed; reload before revising it.")
        if row["revision"] >= 100:
            raise DomainError(429, "REVISION_LIMIT", "A local note supports at most 100 immutable revisions.")
        revision, now = row["revision"] + 1, time.time()
        db.execute(
            "INSERT INTO case_notes VALUES (?,?,?,?,?,?,NULL)",
            (note_id, revision, case_id, body.text, row["evidence_id"], now),
        )
        event(db, case_id, "HUMAN_NOTE_REVISED", note_id)
        return CaseNote(
            note_id=note_id, revision=revision, text=body.text, evidence_id=row["evidence_id"], created_at=now
        )
