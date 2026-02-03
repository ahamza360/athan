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

# shellcheck disable=SC1091
source .venv/bin/activate

pip install -r requirements.txt

if ! command -v mpg123 >/dev/null 2>&1; then
  echo "Warning: mpg123 not found (mp3 playback will not work)." >&2
fi

if ! command -v aplay >/dev/null 2>&1; then
  echo "Warning: aplay not found (wav playback will not work)." >&2
fi

export MY_MASJID_GUID="${MY_MASJID_GUID:-d244c0ab-cf71-40f3-a1a0-7040689051a6}"
export ATHAN_TIMEZONE="${ATHAN_TIMEZONE:-Europe/Stockholm}"
export ATHAN_DATA_DIR="${ATHAN_DATA_DIR:-$ROOT_DIR/data}"
export ATHAN_AUDIO_DIR="${ATHAN_AUDIO_DIR:-$ROOT_DIR/audio}"

HOST="${ATHAN_HOST:-127.0.0.1}"
PORT="${ATHAN_PORT:-8080}"

exec uvicorn app.main:app --host "$HOST" --port "$PORT"
