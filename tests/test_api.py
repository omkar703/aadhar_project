import io
import os

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "timestamp" in body


def test_extract_invalid_type():
    # Send a text file disguised as image content type
    r = client.post(
        "/api/v1/extract-aadhaar",
        files={"file": ("test.txt", b"hello", "text/plain")},
    )
    assert r.status_code in (400, 415)


def test_extract_missing_file():
    r = client.post("/api/v1/extract-aadhaar", files={})
    assert r.status_code == 422
