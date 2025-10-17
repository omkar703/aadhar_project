from __future__ import annotations

import imghdr
import re
from typing import Tuple

from fastapi import UploadFile

from ..config import get_settings


ALLOWED_CONTENT_TYPES = {"image/png", "image/jpeg", "image/jpg"}
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}


class InvalidFileError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.status_code = status_code


async def read_and_validate_upload(file: UploadFile, max_size_mb: int) -> bytes:
    # Validate content type
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise InvalidFileError("UNSUPPORTED_MEDIA_TYPE", "Only PNG and JPEG images are allowed", 415)

    # Read bytes
    data = await file.read()

    # Size check
    size_mb = len(data) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise InvalidFileError("FILE_TOO_LARGE", f"File too large. Max {max_size_mb} MB allowed", 413)

    # Basic signature check
    kind = imghdr.what(None, h=data)
    if kind not in {"png", "jpeg", "jpg"}:
        raise InvalidFileError("INVALID_IMAGE", "Uploaded file is not a valid image", 415)

    return data
