#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

export ATHAN_SOURCE=fake
export ATHAN_TEST_DELAY_SECONDS="${ATHAN_TEST_DELAY_SECONDS:-10}"
export ATHAN_TEST_STEP_MINUTES="${ATHAN_TEST_STEP_MINUTES:-10}"

exec "$ROOT_DIR/run.sh"
