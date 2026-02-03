#!/usr/bin/env bash

# Deployment script for Athan Pi
# Usage: ./deploy.sh [RPI_IP]

TARGET_IP="${1:-192.168.0.8}"
TARGET_DIR="~/Athan"

echo "🚀 Deploying Athan Pi to $TARGET_IP..."

# 1. Sync files (excluding unnecessary ones)
echo "📦 Syncing files..."
rsync -avz \
    --exclude '.git' \
    --exclude '.venv' \
    --exclude '__pycache__' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    ./ "$TARGET_IP:$TARGET_DIR/"

# 2. Restart container on the Pi
echo "🐳 Restarting Docker container on the Pi..."
ssh "$TARGET_IP" "cd $TARGET_DIR && \
    docker compose down && \
    docker compose up --build -d"

echo "✅ Done! Access the UI at http://$TARGET_IP:8000"
echo "📜 View logs with: ssh $TARGET_IP 'docker logs -f athan-pi'"
