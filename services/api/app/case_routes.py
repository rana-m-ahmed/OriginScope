from typing import Annotated

from fastapi import APIRouter, Depends, Response

from . import cases
from .contracts import ReportInfo
from .errors import DomainError
from .workspace_contracts import (
    AnalysisSummary,
    CaseAttachment,
    CaseCreate,
    CaseEvent,
    CaseInfo,
    CaseNote,
    CaseSummary,
    CaseUpdate,
    NoteCreate,
    NoteRevision,
    OwnerInfo,
)


def router(database, store, bearer, idempotency):
    from .owners import authenticate

    routes = APIRouter(prefix="/v1", tags=["private cases"])

    def owner(token: str = Depends(bearer)):
        return authenticate(database, token)

    @routes.get("/owner", response_model=OwnerInfo)
    def identity(account: Annotated[OwnerInfo, Depends(owner)]):
        return account

    @routes.post("/cases", response_model=CaseInfo, status_code=201)
    def create(
        body: CaseCreate,
        account: Annotated[OwnerInfo, Depends(owner)],
        key: Annotated[str | None, Depends(idempotency)],
    ):
        case_id = cases.create_case(database, account.owner_id, body, key)
        return cases.get_case(database, case_id, account.owner_id)

    @routes.get("/cases", response_model=list[CaseSummary])
    def list_cases(account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            return [
                CaseSummary(**dict(r))
                for r in db.execute(
                    "SELECT * FROM cases WHERE owner_id=? ORDER BY created_at DESC LIMIT 100",
                    (account.owner_id,),
                )
            ]

    @routes.get("/cases/{case_id}", response_model=CaseInfo)
    def get(case_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        return cases.get_case(database, case_id, account.owner_id)

    @routes.get("/cases/{case_id}/analyses", response_model=list[AnalysisSummary])
    def analyses(case_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        import time

        with database.connect() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            return [
                AnalysisSummary(**dict(r))
                for r in db.execute(
                    "SELECT a.analysis_id,a.evidence_id,a.status,a.created_at FROM analyses a JOIN case_evidence e USING(evidence_id) WHERE e.case_id=? AND e.retain_until>? ORDER BY a.created_at DESC LIMIT 100",
                    (case_id, time.time()),
                )
            ]

    @routes.get("/cases/{case_id}/reports", response_model=list[ReportInfo])
    def reports(case_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        import time

        with database.connect() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            return [
                ReportInfo(**dict(r))
                for r in db.execute(
                    "SELECT r.report_id,r.analysis_id,r.version,r.status,r.created_at,r.finished_at,r.snapshot_sha256,r.pdf_sha256,r.json_sha256,r.reason_code FROM reports r JOIN analyses a USING(analysis_id) JOIN case_evidence e USING(evidence_id) WHERE r.case_id=? AND e.case_id=? AND e.retain_until>? ORDER BY r.created_at DESC LIMIT 100",
                    (case_id, case_id, time.time()),
                )
            ]

    @routes.patch("/cases/{case_id}", response_model=CaseInfo)
    def update(case_id: str, body: CaseUpdate, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            old = cases.authorized_case(db, case_id, account.owner_id)
            if old["version"] != body.expected_version:
                raise DomainError(409, "REVISION_CONFLICT", "The case changed; reload before editing.")
            db.execute(
                "UPDATE cases SET title=?,description=? WHERE case_id=?",
                (body.title, body.description, case_id),
            )
            cases.event(db, case_id, "CASE_UPDATED")
        return cases.get_case(database, case_id, account.owner_id)

    @routes.delete("/cases/{case_id}", status_code=204)
    def delete(case_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            db.execute("DELETE FROM cases WHERE case_id=?", (case_id,))
            cases.recalculate_retention(db)
        store.reconcile()
        return Response(status_code=204)

    @routes.post("/cases/{case_id}/evidence", response_model=CaseInfo)
    def attach(
        case_id: str,
        body: CaseAttachment,
        account: Annotated[OwnerInfo, Depends(owner)],
        key: Annotated[str | None, Depends(idempotency)],
    ):
        cases.attach(database, case_id, account.owner_id, body, key)
        return cases.get_case(database, case_id, account.owner_id)

    @routes.delete("/cases/{case_id}/evidence/{evidence_id}", status_code=204)
    def detach(case_id: str, evidence_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            db.execute("DELETE FROM case_evidence WHERE case_id=? AND evidence_id=?", (case_id, evidence_id))
            cases.recalculate_retention(db)
            cases.event(db, case_id, "EVIDENCE_DETACHED", evidence_id)
        store.reconcile()
        return Response(status_code=204)

    @routes.post("/cases/{case_id}/notes", response_model=CaseNote, status_code=201)
    def note(
        case_id: str,
        body: NoteCreate,
        account: Annotated[OwnerInfo, Depends(owner)],
        key: Annotated[str | None, Depends(idempotency)],
    ):
        return cases.add_note(database, case_id, account.owner_id, body, key)

    @routes.post("/cases/{case_id}/notes/{note_id}/revisions", response_model=CaseNote, status_code=201)
    def revision(
        case_id: str, note_id: str, body: NoteRevision, account: Annotated[OwnerInfo, Depends(owner)]
    ):
        return cases.revise_note(database, case_id, note_id, account.owner_id, body)

    @routes.get("/cases/{case_id}/notes/{note_id}/history", response_model=list[CaseNote])
    def history(case_id: str, note_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            return [
                CaseNote(**dict(r))
                for r in db.execute(
                    "SELECT * FROM case_notes WHERE case_id=? AND note_id=? ORDER BY revision",
                    (case_id, note_id),
                )
            ]

    @routes.get("/cases/{case_id}/events", response_model=list[CaseEvent])
    def events(case_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            cases.authorized_case(db, case_id, account.owner_id)
            return [
                CaseEvent(**dict(r))
                for r in db.execute(
                    "SELECT * FROM case_events WHERE case_id=? ORDER BY event_id LIMIT 500", (case_id,)
                )
            ]

    return routes
