"""Revoke only disposable campaign grants after immutable local exports exist."""

import json
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.main import create_app

ROOT = Path(".data/rigorous-campaign-20261116")


def run():
    state = json.loads((ROOT / "private-state.json").read_bytes())
    assert state["status"] in ("SCORED", "CLEANED")
    assert (Path("docs/implementation_reports/image-evaluation-20261116") / "EVALUATION.pdf").exists()
    checks = []
    headers = {"Authorization": "Bearer " + state["owner"]["token"]}
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=30) as client:
        for dataset in state["datasets"].values():
            response = client.delete("/v1/benchmarks/datasets/" + dataset["dataset_id"], headers=headers)
            checks.append({"name": "dataset_deleted", "passed": response.status_code in (204, 404)})
        for upload in state["uploads"].values():
            response = client.delete(
                "/v1/evidence/" + upload["receipt"]["evidence_id"],
                headers={"Authorization": "Bearer " + upload["token"]},
            )
            checks.append({"name": "image_capability_removed", "passed": response.status_code in (204, 404)})
        for name in ("case_normalized", "case_preserved"):
            response = client.delete("/v1/cases/" + state[name], headers=headers)
            checks.append({"name": "case_deleted", "passed": response.status_code in (204, 404)})
        for upload in state["uploads"].values():
            response = client.get(
                "/v1/evidence/" + upload["receipt"]["evidence_id"],
                headers={"Authorization": "Bearer " + upload["token"]},
            )
            checks.append({"name": "old_capability_denied", "passed": response.status_code == 404})
        database = Database(Settings().data_dir)
        with database.transaction() as db:
            db.execute(
                "UPDATE owner_keys SET revoked=1 WHERE owner_id IN (?,?)",
                (state["owner"]["owner_id"], state["other"]["owner_id"]),
            )
        for name in ("owner", "other"):
            response = client.get("/v1/cases", headers={"Authorization": "Bearer " + state[name]["token"]})
            checks.append({"name": "disposable_owner_revoked", "passed": response.status_code == 401})
    # Clean the unsuccessful, isolated short-lease harness run too; never touch main user ownership.
    lab = ROOT / "recovery-lab"
    if lab.exists():
        app = create_app(Settings(data_dir=lab.resolve()))
        with app.state.database.connect() as db:
            identifiers = [r[0] for r in db.execute("SELECT evidence_id FROM evidence")]
        with TestClient(app) as client:
            for identifier in identifiers:
                response = client.delete(
                    "/v1/evidence/" + identifier, headers={"Authorization": "Bearer " + "r" * 43}
                )
                checks.append(
                    {"name": "initial_isolated_probe_deleted", "passed": response.status_code in (204, 404)}
                )
    output = {
        "checks": checks,
        "passed": sum(c["passed"] for c in checks),
        "failed": sum(not c["passed"] for c in checks),
        "scope": "Disposable campaign API cases, datasets, grants and owner keys only. Ignored local source/variant files and downloaded reports retained for reproducibility. Shared byte objects may remain under other legitimate grants; no whole-disk erasure claim.",
    }
    (ROOT / "cleanup-results.json").write_text(json.dumps(output, indent=2))
    state["status"] = "CLEANED"
    (ROOT / "private-state.json").write_text(json.dumps(state, indent=2))
    print(json.dumps({"passed": output["passed"], "failed": output["failed"]}))
    assert output["failed"] == 0


if __name__ == "__main__":
    run()
