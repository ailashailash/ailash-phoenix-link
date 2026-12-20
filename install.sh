#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo 'Python 3 is required'; exit 1; }
command -v openssl >/dev/null || { echo 'OpenSSL is required'; exit 1; }
PYV=$(python3 -c 'import sys;print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "Python detected: $PYV"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
mkdir -p certs storage database logs
LAN_IP=$(python3 -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('192.0.2.1',80));print(s.getsockname()[0]);s.close()")
if [[ ! -f certs/localhost.key ]]; then
  openssl req -x509 -newkey rsa:2048 -nodes -keyout certs/localhost.key -out certs/localhost.crt -days 825 -subj '/CN=AILASH PHOENIX LINK' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:${LAN_IP}" >/dev/null 2>&1
  chmod 600 certs/localhost.key
fi
chmod +x run.sh stop.sh uninstall.sh
cat <<EOF

Installation complete.
Start: ./run.sh
Local URL: https://${LAN_IP}:8765
Default dashboard PIN: 246810 (change it with PHOENIX_PIN)
Certificate SAN includes this detected LAN IP. It is self-signed and must be trusted on clients.
EOF
