import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from services.api.app.config import Settings
from services.api.app.main import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(Settings(data_dir=tmp_path / "private"))


@pytest.fixture
def client(app):
    with TestClient(app) as client:
        yield client


def image_bytes(format="PNG", size=(40, 24), **kwargs):
    stream = io.BytesIO()
    Image.new("RGB", size, (92, 130, 173)).save(stream, format=format, **kwargs)
    return stream.getvalue()


def upload(client, content=None, token="a" * 43, key=None, media="image/png"):
    headers = {"Content-Type": media, "Authorization": f"Bearer {token}"}
    if key:
        headers["Idempotency-Key"] = key
    return client.post(
        "/v1/evidence", content=content if content is not None else image_bytes(), headers=headers
    )


def authorization(receipt):
    return {"Authorization": f"Bearer {receipt['access_token']}"}
