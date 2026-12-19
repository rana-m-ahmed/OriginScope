import time

import pytest

from services.api.app.database import Database
from services.api.app.evidence import token_digest
from services.api.app.owners import create_owner
from services.api.app.sessions import cleanup_expired_temporary

from .conftest import upload

ORIGIN = "http://127.0.0.1:3000"


def unlock(client, app):
    owner, key = create_owner(app.state.database, "Session test owner")
    result = client.post("/v1/session", headers={"Authorization": "Bearer " + key, "Origin": ORIGIN})
    assert result.status_code == 200
    return owner, key, result


def test_session_restores_owner_without_exposing_key_and_revokes_on_lock(client, app):
    owner, key, response = unlock(client, app)
    assert response.json()["owner"]["owner_id"] == owner.owner_id
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert key not in response.text and key not in cookie
    with app.state.database.connect() as db:
        row = db.execute("SELECT * FROM workspace_sessions").fetchone()
        assert row["session_hash"] == token_digest(client.cookies.get("originscope_session"))
        assert row["owner_key_hash"] == token_digest(key)
    assert client.get("/v1/owner").json()["owner_id"] == owner.owner_id
    assert client.get("/v1/session").status_code == 200
    headers = {"Origin": ORIGIN, "X-CSRF-Token": response.json()["csrf_token"]}
    case = client.post("/v1/cases", json={"title": "Recovered case"}, headers=headers)
    assert case.status_code == 201
    assert client.get("/v1/cases").json()[0]["title"] == "Recovered case"
    assert client.delete("/v1/session", headers=headers).status_code == 204
    assert client.get("/v1/cases").status_code == 401
    assert client.get("/v1/cases", headers={"Authorization": "Bearer " + key}).status_code == 200


@pytest.mark.parametrize(
    "origin,csrf", [(None, None), (ORIGIN, None), ("http://evil.example", "valid"), (ORIGIN, "wrong")]
)
def test_cookie_mutations_require_origin_and_matching_csrf(client, app, origin, csrf):
    _, _, response = unlock(client, app)
    headers = {}
    if origin:
        headers["Origin"] = origin
    if csrf:
        headers["X-CSRF-Token"] = response.json()["csrf_token"] if csrf == "valid" else csrf
    assert client.post("/v1/cases", json={"title": "Forbidden"}, headers=headers).status_code == 403
    assert client.get("/v1/cases").json() == []


@pytest.mark.parametrize("failure", ["idle", "absolute", "revoked", "owner_expired"])
def test_expired_or_revoked_source_key_ends_session(client, app, failure):
    _, key, _ = unlock(client, app)
    with app.state.database.transaction() as db:
        if failure == "idle":
            db.execute("UPDATE workspace_sessions SET last_seen=?", (time.time() - 1900,))
        elif failure == "absolute":
            db.execute("UPDATE workspace_sessions SET expires_at=?", (time.time() - 1,))
        elif failure == "revoked":
            db.execute("UPDATE owner_keys SET revoked=1 WHERE token_hash=?", (token_digest(key),))
        else:
            db.execute(
                "UPDATE owner_keys SET expires_at=? WHERE token_hash=?", (time.time() - 1, token_digest(key))
            )
    assert client.get("/v1/session").status_code == 401
    assert client.get("/v1/cases").status_code == 401


def test_session_rotation_cross_owner_isolation_and_migration_replay(client, app):
    first, _, response = unlock(client, app)
    old_cookie = client.cookies.get("originscope_session")
    headers = {"Origin": ORIGIN, "X-CSRF-Token": response.json()["csrf_token"]}
    case = client.post("/v1/cases", json={"title": "Private"}, headers=headers).json()
    second, key = create_owner(app.state.database, "Another session owner")
    result = client.post("/v1/session", headers={"Authorization": "Bearer " + key, "Origin": ORIGIN})
    assert result.json()["owner"]["owner_id"] == second.owner_id != first.owner_id
    assert client.get("/v1/cases/" + case["case_id"]).status_code == 404
    assert client.get("/v1/cases", headers={"Authorization": "Bearer " + old_cookie}).status_code == 401
    Database(app.state.settings.data_dir)
    assert client.get("/v1/session").status_code == 200


def test_invalid_key_and_foreign_origin_cannot_create_session(client, app):
    _, key = create_owner(app.state.database, "Origin test")
    assert (
        client.post(
            "/v1/session", headers={"Authorization": "Bearer " + key, "Origin": "https://other.example"}
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/v1/session", headers={"Authorization": "Bearer " + "x" * 43, "Origin": ORIGIN}
        ).status_code
        == 401
    )
    assert not client.cookies.get("originscope_session")


def test_temporary_workspace_runs_cases_without_key_and_lock_erases_it(client, app):
    response = client.post("/v1/session/temporary", headers={"Origin": ORIGIN})
    assert response.status_code == 201
    value = response.json()
    assert value["kind"] == "TEMPORARY"
    assert value["owner"]["label"] == "Temporary workspace"
    assert value["expires_at"] - time.time() <= 24 * 60 * 60
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert "Max-Age=86400" in cookie
    assert "key" not in response.json()

    headers = {"Origin": ORIGIN, "X-CSRF-Token": value["csrf_token"]}
    receipt = upload(client).json()
    assert receipt["expires_at"] <= value["expires_at"]
    case = client.post("/v1/cases", json={"title": "Temporary case"}, headers=headers)
    assert case.status_code == 201
    owner_id = value["owner"]["owner_id"]
    assert client.get("/v1/cases").json()[0]["title"] == "Temporary case"
    assert client.get("/v1/session").json()["kind"] == "TEMPORARY"
    assert client.delete("/v1/session", headers=headers).status_code == 204
    assert client.get("/v1/cases").status_code == 401
    assert client.get(
        f"/v1/evidence/{receipt['evidence_id']}",
        headers={"Authorization": f"Bearer {receipt['access_token']}"},
    ).status_code == 404
    with app.state.database.connect() as db:
        assert not db.execute("SELECT 1 FROM owners WHERE owner_id=?", (owner_id,)).fetchone()
        assert not db.execute("SELECT 1 FROM cases WHERE case_id=?", (case.json()["case_id"],)).fetchone()


def test_expired_temporary_workspace_is_deleted_by_cleanup(client, app):
    response = client.post("/v1/session/temporary", headers={"Origin": ORIGIN})
    owner_id = response.json()["owner"]["owner_id"]
    headers = {"Origin": ORIGIN, "X-CSRF-Token": response.json()["csrf_token"]}
    case = client.post("/v1/cases", json={"title": "Expires"}, headers=headers).json()
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE temporary_workspaces SET expires_at=? WHERE owner_id=?",
            (time.time() - 1, owner_id),
        )
    assert client.get("/v1/session").status_code == 401
    assert cleanup_expired_temporary(app.state.database)
    assert not cleanup_expired_temporary(app.state.database)
    with app.state.database.connect() as db:
        assert not db.execute("SELECT 1 FROM owners WHERE owner_id=?", (owner_id,)).fetchone()
        assert not db.execute("SELECT 1 FROM cases WHERE case_id=?", (case["case_id"],)).fetchone()


def test_temporary_workspace_survives_idle_period_until_absolute_expiry(client, app):
    assert (
        client.post("/v1/session/temporary", headers={"Origin": ORIGIN}).status_code
        == 201
    )
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE workspace_sessions SET last_seen=?",
            (time.time() - 2 * 60 * 60,),
        )
    assert client.get("/v1/session").status_code == 200


def test_temporary_workspace_creation_requires_local_origin(client):
    assert client.post("/v1/session/temporary").status_code == 403
    assert (
        client.post(
            "/v1/session/temporary", headers={"Origin": "https://evil.example"}
        ).status_code
        == 403
    )
    assert not client.cookies.get("originscope_session")


def test_persistent_case_preserves_same_image_after_temporary_cleanup(client, app):
    temporary = client.post("/v1/session/temporary", headers={"Origin": ORIGIN}).json()
    receipt = upload(client).json()
    _, key, session = unlock(client, app)
    headers = {"Origin": ORIGIN, "X-CSRF-Token": session.json()["csrf_token"]}
    case = client.post("/v1/cases", json={"title": "Persistent destination"}, headers=headers).json()
    attached = client.post(
        "/v1/cases/" + case["case_id"] + "/evidence",
        json={"evidence_id": receipt["evidence_id"], "access_token": receipt["access_token"], "retain_days": 7},
        headers={**headers, "Idempotency-Key": "persistent-transfer-key"},
    )
    assert attached.status_code == 200
    assert attached.json()["evidence"][0]["retain_until"] > temporary["expires_at"]
    with app.state.database.transaction() as db:
        db.execute("UPDATE temporary_workspaces SET expires_at=? WHERE owner_id=?",
                   (time.time() - 1, temporary["owner"]["owner_id"]))
    assert cleanup_expired_temporary(app.state.database)
    app.state.store.reconcile()
    path = "/v1/evidence/" + receipt["evidence_id"]
    assert client.get(path + "/content", headers={"Authorization": "Bearer " + key}).status_code == 200
    assert client.get(path, headers={"Authorization": "Bearer " + receipt["access_token"]}).status_code == 404


def test_hosted_gateway_requires_private_header_and_preserves_secure_same_origin_session(tmp_path):
    from dataclasses import replace

    from fastapi.testclient import TestClient

    from services.api.app.config import Settings
    from services.api.app.main import create_app

    settings = Settings(data_dir=tmp_path / "gateway", frontend_origin="https://frontend.example",
                        gateway_secret="g" * 48)
    hosted = create_app(settings)
    gateway = {"X-OriginScope-Gateway": settings.gateway_secret}
    with TestClient(hosted, base_url="https://frontend.example") as client:
        assert client.get("/health/live").status_code == 403
        assert client.post("/v1/session/temporary", headers=gateway | {"Origin": ORIGIN}).status_code == 403
        owner, key = create_owner(hosted.state.database, "Hosted test")
        response = client.post("/v1/session", headers=gateway | {
            "Origin": settings.frontend_origin, "Authorization": "Bearer platform-token",
            "X-OriginScope-Authorization": "Bearer " + key,
        })
        assert response.status_code == 200
        cookie = response.headers["set-cookie"]
        assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=strict" in cookie
        assert key not in response.text and settings.gateway_secret not in response.text
        csrf = response.json()["csrf_token"]
        assert client.get("/v1/session", headers=gateway).json()["owner"]["owner_id"] == owner.owner_id
        assert client.post("/v1/cases", json={"title": "Denied"}, headers=gateway | {
            "Origin": "https://wrong.example", "X-CSRF-Token": csrf,
        }).status_code == 403
        assert client.post("/v1/cases", json={"title": "Allowed"}, headers=gateway | {
            "Origin": settings.frontend_origin, "X-CSRF-Token": csrf,
        }).status_code == 201
        assert client.delete("/v1/session", headers=gateway | {
            "Origin": settings.frontend_origin, "X-CSRF-Token": csrf,
        }).status_code == 204
    with pytest.raises(ValueError):
        replace(settings, frontend_origin=None)
    with pytest.raises(ValueError):
        replace(settings, frontend_origin="https://frontend.example/path")
