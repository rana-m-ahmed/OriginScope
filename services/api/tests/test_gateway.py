"""TrustedGateway boundary tests, retired-route 404 checks, and clean DB schema verification."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.main import create_app

from .conftest import authorization, image_bytes


def test_retired_routes_return_404(client):
    for method, path in (
        ("GET", "/v1/cases"),
        ("POST", "/v1/cases"),
        ("GET", "/v1/benchmarks/datasets"),
        ("GET", "/v1/benchmarks/runs"),
        ("GET", "/v1/session"),
        ("POST", "/v1/session"),
        ("POST", "/v1/session/temporary"),
        ("DELETE", "/v1/session"),
        ("GET", "/v1/owner"),
    ):
        response = client.request(method, path)
        assert response.status_code == 404, f"{method} {path} returned {response.status_code}"


def test_clean_database_schema_has_no_retired_tables(app):
    # Replaying Database() on an already-migrated DB must stay idempotent and clean.
    Database(app.state.settings.data_dir)
    retired = {
        "cases",
        "case_evidence",
        "case_notes",
        "case_events",
        "case_creation_intents",
        "case_attachment_intents",
        "benchmark_datasets",
        "dataset_evidence",
        "benchmark_runs",
        "benchmark_predictions",
        "owners",
        "owner_keys",
        "workspace_sessions",
        "temporary_workspaces",
        "temporary_evidence",
    }
    with app.state.database.connect() as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert not (tables & retired), f"Retired tables present: {sorted(tables & retired)}"
        assert {"stored_objects", "evidence", "analyses", "stages", "findings", "jobs", "reports"} <= tables
        assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_hosted_gateway_enforces_secret_and_forwards_bearer_token(tmp_path):
    settings = Settings(
        data_dir=tmp_path / "gateway",
        frontend_origin="https://frontend.example",
        gateway_secret="g" * 48,
    )
    hosted = create_app(settings)
    gateway = {"X-OriginScope-Gateway": settings.gateway_secret}
    with TestClient(hosted, base_url="https://frontend.example") as client:
        assert client.get("/health/live").status_code == 403
        assert client.get("/health/live", headers={"X-OriginScope-Gateway": "wrong"}).status_code == 403
        assert client.get("/health/live", headers=gateway).status_code == 200
        receipt = client.post(
            "/v1/evidence",
            content=image_bytes(),
            headers=gateway | {"Authorization": "Bearer platform-token", "Content-Type": "image/png"},
        ).json()
        evidence = client.get(
            f"/v1/evidence/{receipt['evidence_id']}",
            headers=gateway
            | {
                "Authorization": "Bearer platform-token",
                "X-OriginScope-Authorization": authorization(receipt)["Authorization"],
            },
        )
        assert evidence.status_code == 200
        assert settings.gateway_secret not in evidence.text
    with pytest.raises(ValueError):
        replace(settings, frontend_origin=None)
    with pytest.raises(ValueError):
        replace(settings, frontend_origin="https://frontend.example/path")
    with pytest.raises(ValueError):
        replace(settings, gateway_secret="too-short")
