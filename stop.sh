#!/usr/bin/env bash
cd "$(dirname "$0")"
if [[ -f phoenix.pid ]]; then kill "$(cat phoenix.pid)" 2>/dev/null || true; rm -f phoenix.pid; echo 'Phoenix Link stopped'; else echo 'No PID file found'; fi
