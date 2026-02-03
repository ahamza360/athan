#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

export ATHAN_SOURCE=fake
export ATHAN_TEST_DELAY_SECONDS="${ATHAN_TEST_DELAY_SECONDS:-10}"
export ATHAN_TEST_STEP_MINUTES="${ATHAN_TEST_STEP_MINUTES:-1}"
export ATHAN_TIMEZONE="${ATHAN_TIMEZONE:-Europe/Stockholm}"
export ATHAN_DATA_DIR="${ATHAN_DATA_DIR:-$ROOT_DIR/data}"
export ATHAN_AUDIO_DIR="${ATHAN_AUDIO_DIR:-$ROOT_DIR/audio}"

exec "$ROOT_DIR/run.sh"
