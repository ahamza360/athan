#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-pi@raspberrypi.local}"
TARGET_DIR="~/athan"

echo "🚀 Deploying to $TARGET..."

rsync -avz --delete \
    --exclude '.git' \
    --exclude '.venv' \
    --exclude '__pycache__' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    --exclude 'data/' \
    ./ "$TARGET:$TARGET_DIR/"

echo "📦 Setting up venv and installing dependencies..."
ssh "$TARGET" "cd $TARGET_DIR && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"

echo "✅ Done! Run on Pi:"
echo "   cd ~/athan && ./ctl.sh install && ./ctl.sh start"
