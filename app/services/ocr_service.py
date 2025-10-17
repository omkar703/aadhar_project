from __future__ import annotations

import re
from typing import Dict, Optional, Tuple

import pytesseract
from PIL import Image

from ..config import Settings, get_settings


def sanitize_text(text: str) -> str:
    # Remove control chars, normalize spaces
    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_aadhaar_info(image: Image.Image, settings: Optional[Settings] = None) -> Tuple[Dict[str, Optional[str]], str]:
    """
    Perform OCR on the image and extract Aadhaar fields.
    Uses exact extraction patterns as per specification, plus robust name heuristics.
    Returns (data_dict, raw_text)
    """
    settings = settings or get_settings()

    # Perform OCR
    text = pytesseract.image_to_string(image, lang=settings.TESSERACT_LANG)

    # Initialize extracted data
    extracted_data: Dict[str, Optional[str]] = {
        "name": None,
        "dob": None,
        "gender": None,
        "aadhaar_number": None,
        "father_name": None,
    }

    # Aadhaar Number
    aadhaar_pattern = r"\b\d{4}\s?\d{4}\s?\d{4}\b"
    aadhaar_matches = re.findall(aadhaar_pattern, text)
    if aadhaar_matches:
        # Keep formatted with spaces XXXX XXXX XXXX
        digits = re.sub(r"\s+", "", aadhaar_matches[0])
        extracted_data["aadhaar_number"] = f"{digits[:4]} {digits[4:8]} {digits[8:12]}"

    # DOB
    dob_patterns = [
        r"DOB[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{4})",
        r"(\d{1,2}[/-]\d{1,2}[/-]\d{4})",
    ]
    for pattern in dob_patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            extracted_data["dob"] = m.group(1)
            break

    # Gender
    if re.search(r"\bMale\b|\bपुरुष\b|MALE", text, flags=re.IGNORECASE):
        extracted_data["gender"] = "Male"
    elif re.search(r"\bFemale\b|\bमहिला\b|FEMALE", text, flags=re.IGNORECASE):
        extracted_data["gender"] = "Female"

    # Name heuristics
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]

    # Find index of DOB line
    dob_idx = -1
    for i, ln in enumerate(lines):
        if re.search(r"DOB|\d{1,2}[/-]\d{1,2}[/-]\d{4}", ln, flags=re.IGNORECASE):
            dob_idx = i
            break

    def is_name_line(ln: str) -> bool:
        lower = ln.lower()
        banned = ["government", "india", "aadhaar", "आधार", "भारत", "dob", "male", "female"]
        if any(b in lower for b in banned):
            return False
        words = ln.split()
        if not (2 <= len(words) <= 4):
            return False
        if not all(len(w) >= 3 for w in words):
            return False
        # Capitalization or mostly alphabetic
        if not all(sum(c.isalpha() for c in w) / max(1, len(w)) > 0.7 for w in words):
            return False
        return True

    # Try lines before DOB
    if dob_idx > 0:
        for i in range(dob_idx - 1, max(-1, dob_idx - 6), -1):
            ln = lines[i]
            if is_name_line(ln):
                extracted_data["name"] = ln
                break

    # Fallback: scan all lines
    if not extracted_data["name"]:
        for ln in lines:
            if is_name_line(ln):
                extracted_data["name"] = ln
                break

    # Father's name (optional)
    for ln in lines:
        m = re.search(r"(?:S/O|D/O|Father|Father's Name|पिता)[:\s-]*(.+)", ln, flags=re.IGNORECASE)
        if m:
            father = m.group(1).strip()
            father = re.sub(r"[^\w\s.]", "", father)
            extracted_data["father_name"] = father
            break

    sanitized_text = sanitize_text(text)
    return extracted_data, sanitized_text
