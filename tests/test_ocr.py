from __future__ import annotations

import io
import os

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def test_ocr_pipeline_dummy_image():
    # Create a small blank image; OCR will likely yield empty, expect 422
    img = Image.new('RGB', (100, 50), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)

    r = client.post(
        "/api/v1/extract-aadhaar",
        files={"file": ("blank.jpg", buf.getvalue(), "image/jpeg")},
    )
    assert r.status_code in (200, 422)
