#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
VENV_PYTHON="$BACKEND_DIR/.venv/bin/python"

# 1. Ensure .env files exist from templates
if [ ! -f "$BACKEND_DIR/.env" ] && [ -f "$BACKEND_DIR/.env.example" ]; then
  cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
  echo "Created backend/.env from .env.example"
fi
if [ ! -f "$FRONTEND_DIR/.env" ] && [ -f "$FRONTEND_DIR/.env.example" ]; then
  cp "$FRONTEND_DIR/.env.example" "$FRONTEND_DIR/.env"
  echo "Created frontend/.env from .env.example"
fi

# 2. Setup backend virtual environment if missing or broken on this device
NEEDS_SETUP=false
if [ ! -x "$VENV_PYTHON" ]; then
  NEEDS_SETUP=true
elif ! "$VENV_PYTHON" -c "import fastapi, uvicorn, sqlalchemy" >/dev/null 2>&1; then
  NEEDS_SETUP=true
fi

if [ "$NEEDS_SETUP" = true ]; then
  echo "Setting up backend dependencies (first-time setup)..."
  PYTHON_BIN="$(command -v python3 || command -v python || true)"
  if [ -z "$PYTHON_BIN" ]; then
    echo "Error: Python 3 is not installed or not in PATH." >&2
    exit 1
  fi
  (cd "$BACKEND_DIR" && rm -rf .venv && "$PYTHON_BIN" -m venv .venv && "$VENV_PYTHON" -m pip install -r requirements.txt)
fi

# 3. Run database migrations
(cd "$BACKEND_DIR" && "$VENV_PYTHON" -m alembic upgrade head)

# 4. Install frontend dependencies if missing
if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  echo "Installing frontend dependencies..."
  (cd "$FRONTEND_DIR" && npm install)
fi

# 5. Start backend and frontend
echo "Starting CareerPath AI Backend (port 8000) and Frontend (port 5173)..."
(cd "$BACKEND_DIR" && "$VENV_PYTHON" -m uvicorn app.main:app --host 0.0.0.0 --port 8000) &
BACKEND_PID=$!

(cd "$FRONTEND_DIR" && npm run dev -- --host 0.0.0.0 --port 5173) &
FRONTEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

echo "App is running! Open http://localhost:5173 (or http://<your-device-ip>:5173)."
wait "$BACKEND_PID" "$FRONTEND_PID"
