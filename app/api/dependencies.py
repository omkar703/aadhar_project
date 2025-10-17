from __future__ import annotations

from fastapi import Depends
from slowapi import Limiter
from slowapi.util import get_remote_address

from ..config import Settings, get_settings
from ..utils.logger import get_logger as _get_logger


def get_logger(settings: Settings = Depends(get_settings)):
    return _get_logger(settings)


def get_limiter() -> Limiter:
    # Created in app.main and stored in app.state; this fallback provides a default if needed
    return Limiter(key_func=get_remote_address)
