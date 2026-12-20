#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
pkg update -y
pkg install -y python openssl
python -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
mkdir -p certs storage database logs
LAN_IP=$(python -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('192.0.2.1',80));print(s.getsockname()[0]);s.close()")
if [[ ! -f certs/localhost.key ]]; then
  openssl req -x509 -newkey rsa:2048 -nodes -keyout certs/localhost.key -out certs/localhost.crt -days 825 -subj '/CN=AILASH PHOENIX LINK' -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:${LAN_IP}"
  chmod 600 certs/localhost.key
fi
chmod +x run.sh stop.sh
echo "Termux install complete. Start with: PHOENIX_PIN='your-strong-pin' ./run.sh"
echo "Keep Termux open and prevent Android from killing it while serving."
