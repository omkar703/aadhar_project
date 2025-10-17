from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image, ImageFile
import io

from ..config import Settings, get_settings
from ..models.schemas import AadhaarData, ErrorResponse, SuccessResponse
from ..services.ocr_service import extract_aadhaar_info
from ..utils.validators import InvalidFileError, read_and_validate_upload
from ..utils.logger import get_logger

api_router = APIRouter()

Image.MAX_IMAGE_PIXELS = 50_000_000  # Safety against decompression bombs
ImageFile.LOAD_TRUNCATED_IMAGES = True


def _timestamp(settings: Settings) -> str:
    return settings.now_iso()


@api_router.get("/health")
async def health(settings: Settings = Depends(get_settings)) -> dict:
    return {"status": "ok", "timestamp": _timestamp(settings)}


@api_router.post("/extract-aadhaar", response_model=SuccessResponse, responses={
    400: {"model": ErrorResponse},
    413: {"model": ErrorResponse},
    415: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
    500: {"model": ErrorResponse},
})
async def extract_aadhaar(
    request: Request,
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
):
    logger = get_logger(settings)

    try:
        data_bytes = await read_and_validate_upload(file, max_size_mb=settings.MAX_FILE_SIZE_MB)
        # Verify image by opening with PIL
        image = Image.open(io.BytesIO(data_bytes))

        extracted, raw_text = extract_aadhaar_info(image, settings)
        if not any(extracted.values()):
            raise HTTPException(status_code=422, detail="No data could be extracted from the image")

        # Anonymize Aadhaar in logs
        masked_aadhaar = None
        if extracted.get("aadhaar_number"):
            masked_aadhaar = extracted["aadhaar_number"].replace(" ", "")
            masked_aadhaar = f"XXXX XXXX {masked_aadhaar[-4:]}"

        logger.info(
            "extraction_success",
            extra={
                "event": "extraction_success",
                "ip": request.client.host if request.client else None,
                "aadhaar_masked": masked_aadhaar,
            },
        )

        resp = SuccessResponse(
            data=AadhaarData(**extracted),
            timestamp=settings.now_iso(),
        )
        return JSONResponse(status_code=200, content=resp.model_dump())

    except InvalidFileError as e:
        logger.warning("invalid_file", extra={"event": "invalid_file", "reason": str(e)})
        return JSONResponse(
            status_code=e.status_code,
            content={
                "success": False,
                "error": {"code": e.code, "message": str(e)},
                "timestamp": settings.now_iso(),
            },
        )
    except HTTPException as e:
        logger.warning("extraction_failed", extra={"event": "extraction_failed", "reason": e.detail})
        return JSONResponse(
            status_code=e.status_code,
            content={
                "success": False,
                "error": {"code": "EXTRACTION_FAILED", "message": e.detail},
                "timestamp": settings.now_iso(),
            },
        )
    except Exception as e:
        logger.exception("ocr_error", exc_info=e)
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {"code": "OCR_ERROR", "message": "Failed to extract information from image"},
                "timestamp": settings.now_iso(),
            },
        )
