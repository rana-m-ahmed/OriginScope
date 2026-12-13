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
