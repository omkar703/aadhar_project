from __future__ import annotations

import os
import time
import uuid
from contextlib import asynccontextmanager
from typing import Callable

import pytesseract
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from .api.routes import api_router
from .config import Settings, get_settings
from .utils.logger import get_logger


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"])  # type: ignore[arg-type]

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Configure Tesseract path
        if settings.TESSERACT_CMD and os.path.exists(settings.TESSERACT_CMD):
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
        yield

    app = FastAPI(
        title="Aadhaar OCR API",
        version="1.0.0",
        docs_url="/docs",
        openapi_url="/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )

    app.state.settings = settings
    app.state.limiter = limiter

    # Logging
    logger = get_logger(settings)

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request ID middleware
    class RequestIDMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next: Callable):
            req_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
            start = time.time()
            response: Response
            try:
                response = await call_next(request)
            finally:
                duration_ms = (time.time() - start) * 1000
                logger.info(
                    "request",
                    extra={
                        "event": "request",
                        "request_id": req_id,
                        "method": request.method,
                        "path": request.url.path,
                        "ip": request.client.host if request.client else None,
                        "status_code": getattr(response, "status_code", None),
                        "duration_ms": round(duration_ms, 2),
                    },
                )
            response.headers["X-Request-ID"] = req_id
            return response

    app.add_middleware(RequestIDMiddleware)

    # Rate limit exception handler
    from slowapi.errors import RateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware
    from slowapi import _rate_limit_exceeded_handler

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

    # Root simple health
    @app.get("/")
    async def root_health():
        return {"status": "healthy", "message": "Aadhaar OCR API is running", "docs": "/docs", "health": "/api/v1/health"}

    # Routers
    app.include_router(api_router, prefix="/api/v1")

    # Global error handler
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception):
        logger.exception("Unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {"code": "SERVER_ERROR", "message": "An unexpected error occurred"},
                "timestamp": settings.now_iso(),
            },
        )

    return app


settings = get_settings()
app = create_app(settings)
