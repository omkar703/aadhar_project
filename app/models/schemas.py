from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AadhaarData(BaseModel):
    name: Optional[str] = None
    dob: Optional[str] = None
    gender: Optional[str] = None
    aadhaar_number: Optional[str] = Field(default=None, description="12-digit Aadhaar number formatted as XXXX XXXX XXXX")
    father_name: Optional[str] = None


class SuccessResponse(BaseModel):
    success: bool = True
    data: AadhaarData
    message: str = "Information extracted successfully"
    timestamp: str


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
    timestamp: str
