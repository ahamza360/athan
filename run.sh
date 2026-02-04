#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. Install Python 3.11+ and retry." >&2
  exit 1
fi

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

export MY_MASJID_GUID="${MY_MASJID_GUID:-d244c0ab-cf71-40f3-a1a0-7040689051a6}"
export ATHAN_TIMEZONE="${ATHAN_TIMEZONE:-Europe/Stockholm}"
export ATHAN_DATA_DIR="${ATHAN_DATA_DIR:-$ROOT_DIR/data}"
export ATHAN_AUDIO_DIR="${ATHAN_AUDIO_DIR:-$ROOT_DIR/audio}"

HOST="${ATHAN_HOST:-0.0.0.0}"
PORT="${ATHAN_PORT:-8000}"

exec uvicorn app.main:app --host "$HOST" --port "$PORT"
