#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

if [[ -x "$PROJECT_ROOT/.pokevenv/bin/python" ]]; then
  PYTHON="$PROJECT_ROOT/.pokevenv/bin/python"
else
  PYTHON="$(command -v python3)"
fi

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8000}"

exec "$PYTHON" -m uvicorn backend.src.app:app --host "$HOST" --port "$PORT" --reload
