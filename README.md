<div align="center">

<img src="assets/banner.svg" alt="AILASH PHOENIX LINK" width="100%">

**One Network. All Your Devices. One Connection.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Backend-Flask-000000?logo=flask)](https://flask.palletsprojects.com/)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows%20%7C%20Termux-informational)](#platform-support)
[![Release](https://img.shields.io/badge/Release-0.1.0-blue)](#)

</div>

AILASH PHOENIX LINK is an early local-network file-sharing application. Run the server on a computer or Android device with Termux, pair a browser using a QR code, approve the device, and exchange files over your private Wi-Fi network.

> **Project status:** Early development / 0.1.0. Read [Implemented vs planned](#implemented-vs-planned) before using it.

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Platform support](#platform-support)
- [Connect a phone](#connect-a-phone)
- [Security](#security)
- [Implemented vs planned](#implemented-vs-planned)
- [Troubleshooting](#troubleshooting)
- [Project structure](#project-structure)
- [Contributing](#contributing)

## Features

- Local HTTPS Flask server
- Desktop dashboard protected by a PIN
- QR-based pairing request and manual approval
- SQLite device registry, device rename and access revocation
- Private storage directory for shared files
- Chunked multi-file uploads (4 MiB chunks; up to configured 8 GiB request limit)
- File listing, download, rename, delete and folder creation APIs
- Clipboard text API (browser/session scoped; not OS-wide clipboard sync)
- Audit-ready transfer records
- Browser screen-capture preview on the device that starts capture

## Architecture

<img src="assets/architecture.svg" alt="AILASH PHOENIX LINK architecture" width="100%">

The server hosts the dashboard and file APIs. Other devices connect through a browser on the same trusted local network.

## Requirements

| Platform | Requirements |
|---|---|
| Kali / Debian / Ubuntu / Linux | Python 3, OpenSSL, `unzip` |
| Windows 10/11 | Python 3, OpenSSL, PowerShell |
| Android Termux | Termux app, Python and OpenSSL packages |
| Client device | Modern browser and same private Wi-Fi |

Python dependencies are listed in `requirements.txt`.

## Quick start

### 1. Download the source

```bash
git clone https://github.com/ailashailash/ailash-phoenix-link.git
cd ailash-phoenix-link
```

Or download the ZIP from the GitHub repository using **Code → Download ZIP**, then extract it.

### 2. Install and run on Kali / Linux

```bash
chmod +x install.sh run.sh stop.sh
./install.sh
PHOENIX_PIN='replace-with-a-strong-pin' ./run.sh
```

Open the HTTPS URL printed by the terminal on the server computer.

### 3. Stop the server

```bash
./stop.sh
```

View logs:

```bash
tail -f logs/server.log
```

## Platform support

### Kali Linux / Debian / Ubuntu

Install system prerequisites (Debian-family example):

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip openssl unzip
```

Extract the ZIP, enter the project folder, then run:

```bash
chmod +x install.sh run.sh stop.sh
./install.sh
PHOENIX_PIN='your-strong-pin' ./run.sh
```

### Other Linux distributions

Install Python 3, its venv support, OpenSSL and unzip using your distribution's package manager. Then use the Linux commands above.

### Windows 10 / 11 (PowerShell)

Install Python 3 and OpenSSL first. During Python installation, enable **Add Python to PATH**. Make sure `openssl.exe` is available in PATH.

Open PowerShell in the extracted project directory:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\install.ps1
$env:PHOENIX_PIN = "replace-with-a-strong-pin"
.\run.ps1
```

The server URL and PIN are printed in the terminal. Keep the PowerShell window open while the server runs. Logs are written under `logs/`.

To stop the process, find the PID in `phoenix.pid` and run:

```powershell
Stop-Process -Id (Get-Content .\phoenix.pid)
Remove-Item .\phoenix.pid
```

### Android (Termux)

Install Termux from a trusted source such as [F-Droid](https://f-droid.org/packages/com.termux/) or the official [Termux GitHub](https://github.com/termux/termux-app) releases. Do not use an obsolete Play Store build.

Move/extract the project into Termux-accessible storage, then:

```bash
termux-setup-storage
pkg update -y
pkg install -y git unzip
git clone https://github.com/ailashailash/ailash-phoenix-link.git
cd ailash-phoenix-link
chmod +x install-termux.sh
./install-termux.sh
PHOENIX_PIN='your-strong-pin' .venv/bin/python app.py
```

The terminal prints the server URL. Keep Termux running and prevent Android battery management from stopping it. Termux is an experimental hosting option; performance and background execution depend on the phone and Android version.

### Android / iPhone / iPad (client)

No native app is included. Use Chrome, Safari or another modern browser:

1. Connect the phone and server to the same private Wi-Fi.
2. Open the server dashboard on the host computer.
3. Scan the QR code from the phone.
4. Submit the pairing request.
5. Approve that request on the desktop dashboard.
6. Use the phone browser's file page to browse, upload and download supported files.

## Phone certificate setup

The development installer creates a self-signed HTTPS certificate. A self-signed certificate is **not automatically trusted** by Android or iOS. The certificate's IP Subject Alternative Name is generated for the host IP detected during installation; if the host IP changes, regenerate the certificate.

For dependable phone access, create a private local CA and issue a server certificate containing the current LAN IP in its Subject Alternative Name, then install and trust that CA on each client device. Do not ignore certificate warnings or expose this early build to the public internet. Browser camera, clipboard and screen-capture APIs may be unavailable until HTTPS is trusted.

## Security

- Pairing requests use a time-limited code and require desktop approval.
- Shared file paths are restricted to the configured `storage/` directory.
- Path traversal is rejected by the file manager.
- Upload filenames are sanitized.
- Dashboard mutation endpoints require a CSRF header.
- Login and pairing endpoints have basic in-process rate limiting.
- Keep the server on a trusted private network and choose a unique PIN.

**Important:** The first-test PIN is `246810` unless overridden. Always set `PHOENIX_PIN` to a strong unique value. This project has not undergone a security audit. Do not port-forward it, expose it to the public internet, or use it for sensitive data.

## Implemented vs planned

### Implemented in 0.1.0

- Local HTTPS server and desktop PIN login
- QR pairing request and desktop approval
- Device registry and revocation
- Storage-root file listing and folder creation
- Chunked upload and file download
- Delete / rename backend APIs
- Clipboard text API
- Dashboard and browser-local screen-capture preview

### Not implemented in 0.1.0

- True WebRTC screen streaming or remote screen mirroring between devices
- Remote touch / mouse / keyboard control
- Full native phone filesystem access
- Resumable upload recovery after browser or server restart
- Server-to-phone OS clipboard injection or background clipboard sync
- WebSocket push notifications
- ZIP / RAR archive operations
- Complete cross-browser and cross-platform QA

The screen button currently previews the browser's own screen capture locally. It does **not** stream the screen to the server or another peer.

## Troubleshooting

| Problem | What to check |
|---|---|
| `Run ./install.sh first` | Run the installer from the project directory. |
| Port 8765 is busy | Stop the other service or configure a free port; update QR URL handling for custom ports in this early release. |
| Phone cannot open the URL | Confirm same Wi-Fi, correct LAN IP, firewall access to TCP 8765 and no AP/client isolation. |
| Certificate warning | Trust a correctly issued local CA/server certificate; the generated self-signed certificate is not automatically trusted. |
| Pairing code expired | Refresh the desktop dashboard and scan the newly generated QR code. |
| Python package install fails | Check Python version, internet access and venv support. |
| Linux firewall blocks access | Allow TCP 8765 only on your trusted private network. |

## Project structure

```text
ailash-phoenix-link/
├── app.py
├── config.py
├── backend/
│   ├── devices.py
│   ├── file_manager.py
│   ├── network.py
│   ├── pairing.py
│   ├── security.py
│   ├── transfer_engine.py
│   ├── webrtc.py
│   └── websocket.py
├── frontend/
│   ├── static/
│   └── templates/
├── assets/
│   ├── banner.svg
│   └── architecture.svg
├── tests/
├── install.sh
├── install.ps1
├── install-termux.sh
├── run.sh
├── run.ps1
├── stop.sh
├── requirements.txt
└── README.md
```

## Tests

After installing dependencies:

```bash
.venv/bin/python -m pytest -q
```

If pytest is not installed in the virtual environment:

```bash
.venv/bin/pip install pytest
.venv/bin/python -m pytest -q
```

## Contributing

Issues, bug reports and pull requests are welcome. Please include your operating system, Python version, reproduction steps and relevant redacted logs. Never post PINs, private keys, certificates, session secrets or personal files.

## License

No license file is currently included. All rights are reserved by default until the project owner adds an explicit open-source license.
# ailash-phoenix-link
# ailash-phoenix-link
