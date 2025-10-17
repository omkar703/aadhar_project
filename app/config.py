from __future__ import annotations

import os
from datetime import datetime, timezone
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Server
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    DEBUG: bool = Field(default=False)
    ENVIRONMENT: str = Field(default="production")

    # CORS
    ALLOWED_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:3000"])  # comma-separated in .env

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=100)

    # File Upload
    MAX_FILE_SIZE_MB: int = Field(default=10)

    # Tesseract
    TESSERACT_CMD: str = Field(default="/usr/bin/tesseract")
    TESSERACT_LANG: str = Field(default="eng+hin")

    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_DIR: str = Field(default="./logs")

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", case_sensitive=False)

    def now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    @classmethod
    def parse_origins(cls, origins_str: str | None) -> list[str]:
        if not origins_str:
            return []
        return [o.strip() for o in origins_str.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    # Support ALLOWED_ORIGINS as comma-separated when coming from env
    s = Settings()
    if isinstance(s.ALLOWED_ORIGINS, str):  # type: ignore[unreachable]
        s.ALLOWED_ORIGINS = Settings.parse_origins(s.ALLOWED_ORIGINS)  # type: ignore[assignment]
    # Ensure log dir exists
    os.makedirs(s.LOG_DIR, exist_ok=True)
    return s
