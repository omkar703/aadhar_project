from __future__ import annotations

from fastapi import Depends

from ..config import Settings, get_settings

__all__ = ["get_settings", "Settings"]
