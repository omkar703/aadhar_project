from __future__ import annotations

import logging
import logging.handlers
import os
from typing import Optional

from ..config import Settings, get_settings

_LOGGER: Optional[logging.Logger] = None


def get_logger(settings: Optional[Settings] = None) -> logging.Logger:
    global _LOGGER
    if _LOGGER:
        return _LOGGER

    settings = settings or get_settings()

    logger = logging.getLogger("aadhaar_ocr_api")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    fmt = logging.Formatter(
        fmt=(
            "%(asctime)s %(levelname)s %(name)s "
            "%(message)s | extra=%(extra)s"
        )
    )

    # File handler with rotation
    log_path = os.path.join(settings.LOG_DIR, "app.log")
    fh = logging.handlers.RotatingFileHandler(log_path, maxBytes=10 * 1024 * 1024, backupCount=5)
    fh.setFormatter(fmt)
    fh.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    ch.setLevel(getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

    if not logger.handlers:
        logger.addHandler(fh)
        logger.addHandler(ch)

    # Adapter to always have 'extra' in records
    class ExtraAdapter(logging.LoggerAdapter):
        def process(self, msg, kwargs):
            extra = kwargs.get("extra", {})
            kwargs["extra"] = {"extra": extra}
            return msg, kwargs

    _LOGGER = ExtraAdapter(logger, {})  # type: ignore[assignment]
    return _LOGGER  # type: ignore[return-value]
