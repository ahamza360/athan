#!/bin/bash
# Athan control - works locally and on Raspberry Pi

DIR="$(cd "$(dirname "$0")" && pwd)"

case "$1" in
  install)
    sed "s|USER_PLACEHOLDER|$USER|g; s|DIR_PLACEHOLDER|$DIR|g" "$DIR/athan.service" | sudo tee /etc/systemd/system/athan.service > /dev/null
    sudo systemctl daemon-reload
    sudo systemctl enable athan
    echo "Installed. Run: $0 start" ;;
  start)
    if [ -f /etc/systemd/system/athan.service ]; then
      sudo systemctl start athan
    else
      cd "$DIR" && ./run.sh > /tmp/athan.log 2>&1 &
      echo "Started"
    fi ;;
  stop)
    if [ -f /etc/systemd/system/athan.service ]; then
      sudo systemctl stop athan
    else
      pkill -f "uvicorn app.main" && echo "Stopped"
    fi ;;
  status)
    if [ -f /etc/systemd/system/athan.service ]; then
      sudo systemctl status athan
    else
      pgrep -f "uvicorn app.main" > /dev/null && echo "Running" || echo "Stopped"
    fi ;;
  logs)
    if [ -f /etc/systemd/system/athan.service ]; then
      sudo journalctl -u athan --no-pager
    else
      cat /tmp/athan.log
    fi ;;
  *) echo "Usage: $0 {install|start|stop|status|logs}" ;;
esac
