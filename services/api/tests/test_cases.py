import json
import time
from concurrent.futures import ThreadPoolExecutor

from services.api.app.owners import create_owner
from services.worker.pipeline import Worker

from .conftest import authorization, upload
from .test_analysis import start


def account(app, label="Analyst"):
    info, token = create_owner(app.state.database, label)
    return info, token, {"Authorization": "Bearer " + token}


def new_case(client, headers, title="Private review", key="case-create-key"):
    response = client.post("/v1/cases", json={"title": title}, headers={**headers, "Idempotency-Key": key})
    assert response.status_code == 201, response.text
    return response.json()


def test_case_identity_isolation_revisions_and_idempotency(app, client):
    _, token, headers = account(app)
    _, _, other = account(app, "Other")
    case = new_case(client, headers)
    path = f"/v1/cases/{case['case_id']}"
    assert new_case(client, headers)["case_id"] == case["case_id"]
    assert (
        client.post(
            "/v1/cases", json={"title": "Changed"}, headers={**headers, "Idempotency-Key": "case-create-key"}
        ).status_code
        == 409
    )
    assert client.get(path, headers=other).status_code == 404
    assert client.get(path + "/analyses", headers=other).status_code == 404
    assert client.get(path + "/reports", headers=other).status_code == 404
    assert client.get("/v1/cases", headers=other).json() == []
    assert client.get("/v1/cases").status_code == 401
    assert token not in json.dumps(client.get(path, headers=headers).json())
    updated = client.patch(
        path, json={"title": "Updated case", "expected_version": case["version"]}, headers=headers
    )
    assert updated.status_code == 200
    assert new_case(client, headers)["case_id"] == case["case_id"]
    assert (
        client.patch(
            path, json={"title": "Stale", "expected_version": case["version"]}, headers=headers
        ).status_code
        == 409
    )
    note = client.post(
        path + "/notes",
        json={"text": "<script>human statement</script>"},
        headers={**headers, "Idempotency-Key": "human-note-key"},
    ).json()
    assert note["kind"] == "HUMAN_NOTE"
    assert (
        client.post(
            path + "/notes",
            json={"text": "<script>human statement</script>"},
            headers={**headers, "Idempotency-Key": "human-note-key"},
        ).json()["note_id"]
        == note["note_id"]
    )
    revision = client.post(
        path + f"/notes/{note['note_id']}/revisions",
        json={"text": "Second version", "expected_revision": 1},
        headers=headers,
    )
    assert revision.status_code == 201 and revision.json()["revision"] == 2
    assert (
        client.post(
            path + f"/notes/{note['note_id']}/revisions",
            json={"text": "Lost update", "expected_revision": 1},
            headers=headers,
        ).status_code
        == 409
    )
    history = client.get(path + f"/notes/{note['note_id']}/history", headers=headers).json()
    assert [n["revision"] for n in history] == [1, 2]
    assert client.get(path + f"/notes/{note['note_id']}/history", headers=other).status_code == 404
    assert client.get(path + "/events", headers=headers).json()
    assert client.delete(path, headers=other).status_code == 404


def test_case_attachment_expiry_retention_and_erase(app, client):
    _, _, headers = account(app)
    _, _, other = account(app, "Other")
    case = new_case(client, headers)
    receipt = upload(client).json()
    path = f"/v1/cases/{case['case_id']}"
    file_path = f"/v1/evidence/{receipt['evidence_id']}"
    body = {"evidence_id": receipt["evidence_id"], "access_token": receipt["access_token"], "retain_days": 7}
    assert (
        client.post(path + "/evidence", json={**body, "access_token": "wrong"}, headers=headers).status_code
        == 404
    )
    assert (
        client.post(path + "/evidence", json={**body, "retain_days": 31}, headers=headers).status_code == 422
    )
    assert client.post(path + "/evidence", json=body, headers=headers).status_code == 200
    assert client.get(file_path + "/preview", headers=other).status_code == 404
    with app.state.database.transaction() as db:
        db.execute(
            "UPDATE evidence SET expires_at=? WHERE evidence_id=?", (time.time() - 1, receipt["evidence_id"])
        )
    app.state.store.reconcile()
    assert client.get(file_path, headers=authorization(receipt)).status_code == 404
    assert client.get(file_path + "/content", headers=headers).status_code == 200
    assert client.get(file_path + "/preview", headers=headers).status_code == 200
    assert (
        client.post(
            path + "/evidence",
            json={"evidence_id": receipt["evidence_id"], "retain_days": 2},
            headers=headers,
        ).status_code
        == 200
    )
    assert client.delete(path, headers=headers).status_code == 204
    assert client.get(file_path, headers=headers).status_code == 404
    assert not app.state.store.original(receipt["sha256"]).exists()
    assert (
        client.post(
            "/v1/evidence", content=b"not an image", headers={**headers, "Content-Type": "image/png"}
        ).json()["code"]
        == "TOKEN_SCOPE_MISMATCH"
    )


def test_case_report_freezes_notes_and_requires_owner(app, client):
    _, _, headers = account(app)
    case = new_case(client, headers)
    receipt = upload(client).json()
    path = f"/v1/cases/{case['case_id']}"
    client.post(
        path + "/evidence",
        json={
            "evidence_id": receipt["evidence_id"],
            "access_token": receipt["access_token"],
            "retain_days": 1,
        },
        headers=headers,
    )
    note = client.post(
        path + "/notes",
        json={"text": "Case hypothesis, not a finding.", "evidence_id": receipt["evidence_id"]},
        headers=headers,
    ).json()
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    body = {"analysis_id": run["analysis_id"], "case_id": case["case_id"], "include_case_notes": True}
    assert client.post("/v1/reports", json=body, headers=authorization(receipt)).status_code == 401
    report = client.post("/v1/reports", json=body, headers=headers)
    assert report.status_code == 202, report.text
    assert worker.process_one()
    report_path = f"/v1/reports/{report.json()['report_id']}"
    summaries = client.get(path + "/analyses", headers=headers)
    assert summaries.status_code == 200 and summaries.json()[0]["analysis_id"] == run["analysis_id"]
    history = client.get(path + "/reports", headers=headers)
    assert history.status_code == 200 and history.json()[0]["report_id"] == report.json()["report_id"]
    assert "pdf" not in history.json()[0] and "snapshot" not in history.json()[0]
    snapshot = client.get(report_path + "/json", headers=headers).json()
    assert snapshot["case_context"]["notes"][0]["text"] == "Case hypothesis, not a finding."
    assert client.get(report_path + "/document", headers=headers).json()["case_id"] == case["case_id"]
    assert client.get(report_path + "/document", headers=authorization(receipt)).status_code == 404
    assert client.get(report_path + "/pdf", headers=authorization(receipt)).status_code == 404
    client.post(
        path + f"/notes/{note['note_id']}/revisions",
        json={"text": "Revised hypothesis", "expected_revision": 1},
        headers=headers,
    )
    assert client.get(report_path + "/json", headers=headers).json() == snapshot
    assert client.delete(path, headers=headers).status_code == 204
    assert client.get(report_path + "/pdf", headers=headers).status_code == 404


def test_case_report_keeps_the_latest_fifty_notes_in_reading_order(app, client):
    _, _, headers = account(app)
    case = new_case(client, headers)
    receipt = upload(client).json()
    path = f"/v1/cases/{case['case_id']}"
    client.post(
        path + "/evidence",
        json={"evidence_id": receipt["evidence_id"], "access_token": receipt["access_token"], "retain_days": 1},
        headers=headers,
    )
    for index in range(53):
        assert client.post(path + "/notes", json={"text": f"Note {index:02d}"}, headers=headers).status_code == 201
    run = start(client, receipt)
    worker = Worker(app.state.settings, app.state.database, app.state.store)
    assert worker.process_one()
    body = {"analysis_id": run["analysis_id"], "case_id": case["case_id"], "include_case_notes": True}
    report = client.post("/v1/reports", json=body, headers=headers)
    assert report.status_code == 202, report.text
    assert worker.process_one()
    notes = client.get(f"/v1/reports/{report.json()['report_id']}/json", headers=headers).json()["case_context"]["notes"]
    assert [n["text"] for n in notes] == [f"Note {index:02d}" for index in range(3, 53)]


def test_owner_revocation_and_concurrent_note_revision(app, client):
    info, _, headers = account(app)
    case = new_case(client, headers)
    path = f"/v1/cases/{case['case_id']}"
    note = client.post(path + "/notes", json={"text": "Initial"}, headers=headers).json()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(
                lambda text: (
                    client.post(
                        path + f"/notes/{note['note_id']}/revisions",
                        json={"text": text, "expected_revision": 1},
                        headers=headers,
                    ).status_code
                ),
                ["A", "B"],
            )
        )
    assert sorted(results) == [201, 409]
    with app.state.database.transaction() as db:
        db.execute("UPDATE owner_keys SET revoked=1 WHERE owner_id=?", (info.owner_id,))
    assert client.get(path, headers=headers).status_code == 401


def test_attachment_intent_replay_does_not_extend_or_duplicate_history(app, client):
    _, _, headers = account(app)
    _, _, other = account(app, "Different owner")
    case = new_case(client, headers)
    receipt = upload(client).json()
    path = "/v1/cases/" + case["case_id"]
    body = {"evidence_id": receipt["evidence_id"], "access_token": receipt["access_token"], "retain_days": 7}
    keyed = {**headers, "Idempotency-Key": "attachment-retry-key"}
    first = client.post(path + "/evidence", json=body, headers=keyed)
    assert first.status_code == 200
    second = client.post(path + "/evidence", json=body, headers=keyed)
    assert second.status_code == 200
    assert first.json()["evidence"] == second.json()["evidence"]
    events = client.get(path + "/events", headers=headers).json()
    assert sum(e["action"] == "EVIDENCE_ATTACHED" for e in events) == 1
    assert client.post(path + "/evidence", json={**body, "retain_days": 8}, headers=keyed).status_code == 409
    assert client.post(path + "/evidence", json=body, headers={**other, "Idempotency-Key": "attachment-retry-key"}).status_code == 404
    assert client.delete(path + "/evidence/" + receipt["evidence_id"], headers=headers).status_code == 204
    assert client.post(path + "/evidence", json=body, headers=keyed).status_code == 409
    assert client.get(path, headers=headers).json()["evidence"] == []
