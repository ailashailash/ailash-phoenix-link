#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ -x .venv/bin/python ]] || { echo 'Run ./install.sh first'; exit 1; }
mkdir -p logs
if [[ -f phoenix.pid ]] && kill -0 "$(cat phoenix.pid)" 2>/dev/null; then echo 'Already running'; exit 0; fi
export PHOENIX_PIN="${PHOENIX_PIN:-246810}"
nohup .venv/bin/python app.py "$@" >>logs/server.log 2>&1 & echo $! > phoenix.pid
sleep 2
if kill -0 "$(cat phoenix.pid)" 2>/dev/null; then IP=$(hostname -I | awk '{print $1}'); echo "AILASH PHOENIX LINK: https://${IP}:8765"; echo "Dashboard PIN: ${PHOENIX_PIN}"; else echo 'Startup failed. See logs/server.log'; cat logs/server.log; exit 1; fi
