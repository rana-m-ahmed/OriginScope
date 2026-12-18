import hashlib
import json
import time
from typing import Annotated

from fastapi import APIRouter, Depends, Response

from . import benchmarks
from .benchmark_contracts import BenchmarkInfo, BenchmarkRequest, BenchmarkSummary, DatasetCreate, DatasetInfo
from .cases import recalculate_retention
from .errors import DomainError
from .owners import authenticate
from .workspace_contracts import OwnerInfo


def router(database, settings, store, bearer, idempotency):
    routes = APIRouter(prefix="/v1/benchmarks", tags=["private benchmark lab"])

    def owner(token: str = Depends(bearer)):
        return authenticate(database, token)

    @routes.post("/datasets", response_model=DatasetInfo, status_code=201)
    def create(
        body: DatasetCreate,
        account: Annotated[OwnerInfo, Depends(owner)],
        key: Annotated[str | None, Depends(idempotency)],
    ):
        dataset_id = benchmarks.register_dataset(database, account.owner_id, body, key)
        return benchmarks.dataset_info(database, dataset_id, account.owner_id)

    @routes.get("/datasets", response_model=list[DatasetInfo])
    def list_datasets(account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            ids = [
                r[0]
                for r in db.execute(
                    "SELECT dataset_id FROM benchmark_datasets WHERE owner_id=? ORDER BY created_at DESC LIMIT 100",
                    (account.owner_id,),
                )
            ]
        return [benchmarks.dataset_info(database, identifier, account.owner_id) for identifier in ids]

    @routes.get("/datasets/{dataset_id}", response_model=DatasetInfo)
    def get(dataset_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        return benchmarks.dataset_info(database, dataset_id, account.owner_id)

    @routes.post("/datasets/{dataset_id}/preflight", response_model=DatasetInfo)
    def inspect(dataset_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            row = benchmarks.authorized_dataset(db, dataset_id, account.owner_id)
            from .benchmark_preflight import preflight

            result = preflight(json.loads(row["manifest"]))
            db.execute(
                "UPDATE benchmark_datasets SET preflight=? WHERE dataset_id=?",
                (result.model_dump_json(), dataset_id),
            )
        return benchmarks.dataset_info(database, dataset_id, account.owner_id)

    @routes.delete("/datasets/{dataset_id}", status_code=204)
    def delete(dataset_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            benchmarks.authorized_dataset(db, dataset_id, account.owner_id)
            db.execute("DELETE FROM benchmark_datasets WHERE dataset_id=?", (dataset_id,))
            recalculate_retention(db)
        store.reconcile()
        return Response(status_code=204)

    @routes.post("/runs", response_model=BenchmarkInfo, status_code=202)
    def start(
        body: BenchmarkRequest,
        account: Annotated[OwnerInfo, Depends(owner)],
        key: Annotated[str | None, Depends(idempotency)],
    ):
        run_id = benchmarks.create_run(database, settings, account.owner_id, body, key)
        return benchmarks.run_info(database, run_id, account.owner_id)

    @routes.get("/datasets/{dataset_id}/runs", response_model=list[BenchmarkSummary])
    def run_history(dataset_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            benchmarks.authorized_dataset(db, dataset_id, account.owner_id)
            return [
                BenchmarkSummary(
                    **{
                        **dict(r),
                        "model_id": json.loads(r["spec"]).get("model_id", "soko-786") if r["spec"] else "soko-786",
                    }
                )
                for r in db.execute(
                    "SELECT run_id,dataset_id,status,spec_sha256,spec,created_at,finished_at,reason_code FROM benchmark_runs WHERE dataset_id=? AND owner_id=? ORDER BY created_at DESC LIMIT 100",
                    (dataset_id, account.owner_id),
                )
            ]

    @routes.get("/runs/{run_id}", response_model=BenchmarkInfo)
    def run(run_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        return benchmarks.run_info(database, run_id, account.owner_id)

    @routes.post("/runs/{run_id}/cancel", response_model=BenchmarkInfo)
    def cancel(run_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.transaction() as db:
            old = benchmarks.authorized_run(db, run_id, account.owner_id)
            if old["status"] in ("QUEUED", "RUNNING"):
                db.execute(
                    "UPDATE benchmark_runs SET cancel_requested=1,status=?,finished_at=? WHERE run_id=?",
                    (
                        "CANCELLED" if old["status"] == "QUEUED" else old["status"],
                        time.time() if old["status"] == "QUEUED" else None,
                        run_id,
                    ),
                )
        return benchmarks.run_info(database, run_id, account.owner_id)

    @routes.get("/runs/{run_id}/export")
    def export(run_id: str, account: Annotated[OwnerInfo, Depends(owner)]):
        with database.connect() as db:
            row = benchmarks.authorized_run(db, run_id, account.owner_id)
            if row["status"] in ("QUEUED", "RUNNING"):
                raise DomainError(409, "BENCHMARK_NOT_FINAL", "Wait for a terminal benchmark revision.")
            spec = json.loads(row["spec"])
        payload = json.dumps(
            {
                "schema": "benchmark-export-v1",
                "run": benchmarks.run_info(database, run_id, account.owner_id).model_dump(),
                "spec": spec,
            },
            sort_keys=True,
        ).encode()
        return Response(
            payload,
            media_type="application/json",
            headers={
                "Content-Disposition": 'attachment; filename="benchmark.json"',
                "X-Artifact-SHA256": hashlib.sha256(payload).hexdigest(),
            },
        )

    return routes
