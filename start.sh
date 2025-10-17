#!/usr/bin/env bash
set -euo pipefail

# Load environment variables if .env exists
if [[ -f .env ]]; then
  set -a
  source .env
  set +a
fi

# Optionally install dependencies (default: install)
INSTALL_DEPS=${INSTALL_DEPS:-1}
if [[ "$INSTALL_DEPS" == "1" ]]; then
  pip3 install -r requirements.txt
fi

HOST=${HOST:-0.0.0.0}
PORT=${PORT:-8000}

# Hint about tesseract path if provided
if [[ -n "${TESSERACT_CMD:-}" ]]; then
  echo "Using Tesseract at $TESSERACT_CMD"
fi

exec python3 -m uvicorn app.main:app --host "$HOST" --port "$PORT"
