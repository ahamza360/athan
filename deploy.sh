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

echo "📦 Installing dependencies on target..."
ssh "$TARGET" "cd $TARGET_DIR && ./run.sh &"

echo "✅ Done! Access at http://$TARGET:8000"
