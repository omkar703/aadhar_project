# Aadhaar OCR API

A production-ready FastAPI backend to extract information from Aadhaar card images using Tesseract OCR.

## Features
- Upload Aadhaar image (PNG/JPG/JPEG) securely
- Extract Name, DOB, Gender, Aadhaar Number (+ father name when available)
- Robust validation and error handling
- Rate limiting per-IP
- CORS support
- Structured logging with rotation
- Docker setup (optional)

## Prerequisites
- Python 3.10+
- Tesseract OCR installed (Linux path default: `/usr/bin/tesseract`)
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
  - Optional languages: `sudo apt-get install tesseract-ocr-hin`

## Setup (local, no Docker)
1. Clone or create the project directory.
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy environment file and adjust if needed:
   ```bash
   cp .env.example .env
   ```
5. Run the server:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir .
   ```

## API Endpoints
- GET `/api/v1/health` — health check
- POST `/api/v1/extract-aadhaar` — multipart/form-data with `file` field
- GET `/docs` — Swagger UI

### Sample cURL
```bash
curl http://localhost:8000/api/v1/health

curl -X POST http://localhost:8000/api/v1/extract-aadhaar \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/aadhaar.jpg"
```

## Response Examples
Success:
```json
{
  "success": true,
  "data": {
    "name": "Dayanand Ningayya Mayur",
    "dob": "01/07/1969",
    "gender": "Male",
    "aadhaar_number": "4828 8429 4931",
    "father_name": "Sudhdan Khan"
  },
  "message": "Information extracted successfully",
  "timestamp": "2025-10-17T10:30:00Z"
}
```
Error:
```json
{
  "success": false,
  "error": { "code": "EXTRACTION_FAILED", "message": "Failed to extract information from image" },
  "timestamp": "2025-10-17T10:30:00Z"
}
```

## Testing
```bash
pytest -q
```

## Docker (later)
- `Dockerfile` and `docker-compose.yml` included for future containerization.

## Troubleshooting
- Missing Tesseract: install and ensure `TESSERACT_CMD` points to the binary.
- 415 errors: only PNG/JPEG are supported.
- 413 errors: image exceeds `MAX_FILE_SIZE_MB`.
