#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
./stop.sh || true
read -r -p 'Delete virtual environment, certificates, database, logs and shared files? [y/N] ' ans
if [[ "$ans" =~ ^[Yy]$ ]]; then rm -rf .venv certs database logs storage; echo 'Local data removed.'; else echo 'Project data preserved.'; fi
