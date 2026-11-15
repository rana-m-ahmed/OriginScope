import hashlib
import io
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from services.api.app.main import create_app

from .conftest import authorization, image_bytes, upload


@pytest.mark.parametrize(
    "format,media", [("JPEG", "image/jpeg"), ("PNG", "image/png"), ("WEBP", "image/webp")]
)
def test_original_and_sanitized_preview(client, format, media):
    original = image_bytes(format)
    response = upload(client, original, media=media)
    assert response.status_code == 201, response.text
    receipt = response.json()
    assert receipt["sha256"] == hashlib.sha256(original).hexdigest()
    path = f"/v1/evidence/{receipt['evidence_id']}"
    assert client.get(path + "/content", headers=authorization(receipt)).content == original
    preview = client.get(path + "/preview", headers=authorization(receipt))
    assert preview.headers["cache-control"] == "no-store"
    assert hashlib.sha256(preview.content).hexdigest() == receipt["preview_sha256"]
    with Image.open(io.BytesIO(preview.content)) as raster:
        assert not raster.getexif()
        assert raster.format == "JPEG"
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer " + "b" * 43}).status_code == 404


def test_duplicates_and_delete(client, app):
    first = upload(client).json()
    second = upload(client, token="b" * 43).json()
    with app.state.database.connect() as db:
        assert db.execute("SELECT ref_count FROM stored_objects").fetchone()[0] == 2
    assert (
        client.delete(f"/v1/evidence/{first['evidence_id']}", headers=authorization(second)).status_code
        == 404
    )
    assert (
        client.delete(f"/v1/evidence/{first['evidence_id']}", headers=authorization(first)).status_code == 204
    )
    assert (
        client.get(f"/v1/evidence/{second['evidence_id']}/preview", headers=authorization(second)).status_code
        == 200
    )
    assert (
        client.delete(f"/v1/evidence/{second['evidence_id']}", headers=authorization(second)).status_code
        == 204
    )
    assert not list((app.state.settings.data_dir / "originals").iterdir())
    assert not list((app.state.settings.data_dir / "previews").iterdir())


def test_idempotency_payload_conflict(client):
    first = upload(client, key="retry-key-1")
    assert first.status_code == 201
    assert upload(client, key="retry-key-1").json()["evidence_id"] == first.json()["evidence_id"]
    assert upload(client, image_bytes(size=(42, 24)), key="retry-key-1").status_code == 409
    # A different token cannot discover or receive the prior receipt.
    assert (
        upload(client, token="b" * 43, key="retry-key-1").json()["evidence_id"] != first.json()["evidence_id"]
    )


@pytest.mark.parametrize(
    "content,media,status",
    [
        (b"<script>alert(1)</script>", "image/png", 422),
        (b"", "image/png", 422),
        (b"GIF89a", "image/gif", 415),
        (image_bytes(), "image/jpeg", 415),
        (image_bytes()[:30], "image/png", 422),
    ],
)
def test_bad_uploads_leave_no_files(client, app, content, media, status):
    response = upload(client, content, media=media)
    assert response.status_code == status, response.text
    assert response.json()["trace_id"] == response.headers["x-trace-id"]
    assert "Traceback" not in response.text
    assert not list((app.state.settings.data_dir / "quarantine").iterdir())


def test_limits(app):
    settings = replace(app.state.settings, max_bytes=100)
    with TestClient(create_app(settings)) as client:
        assert upload(client, b"x" * 101).status_code == 413
        assert (
            client.post(
                "/v1/evidence", content=iter([b"a" * 60, b"b" * 60]), headers={"Content-Type": "image/png"}
            ).status_code
            == 413
        )
    with TestClient(create_app(replace(settings, max_bytes=10000, max_pixels=100))) as client:
        assert upload(client).status_code == 422


def test_orientation_and_private_metadata(client):
    exif = Image.Exif()
    exif[274] = 6
    exif[271] = "<script>camera</script>"
    content = image_bytes("JPEG", exif=exif)
    receipt = upload(client, content, media="image/jpeg").json()
    response = client.get(f"/v1/evidence/{receipt['evidence_id']}/preview", headers=authorization(receipt))
    with Image.open(io.BytesIO(response.content)) as preview:
        assert preview.size == (24, 40)
        assert not preview.getexif()


def test_expiry_and_orphan_recovery(client, app):
    receipt = upload(client).json()
    orphan = app.state.store.original("0" * 64)
    orphan.write_bytes(b"orphan after atomic rename before DB commit")
    with app.state.database.transaction() as db:
        db.execute("UPDATE evidence SET expires_at=?", (time.time() - 1,))
    assert (
        client.get(f"/v1/evidence/{receipt['evidence_id']}", headers=authorization(receipt)).status_code
        == 404
    )
    app.state.store.reconcile()
    assert not orphan.exists()
    assert not app.state.store.original(receipt["sha256"]).exists()


def test_parallel_duplicate_refcounts(client, app):
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda n: upload(client, token=str(n) * 43), range(4)))
    assert all(r.status_code == 201 for r in responses), [r.text for r in responses]
    with app.state.database.connect() as db:
        assert db.execute("SELECT ref_count FROM stored_objects").fetchone()[0] == 4
