$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python 3 is required. Install it from https://www.python.org/downloads/windows/ and enable Add Python to PATH."
}
if (-not (Get-Command openssl -ErrorAction SilentlyContinue)) {
    throw "OpenSSL is required. Install OpenSSL and ensure openssl.exe is on PATH."
}

py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

New-Item -ItemType Directory -Force certs, storage, database, logs | Out-Null
$lanIP = (Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object { $_.IPAddress -notlike "127.*" -and $_.PrefixOrigin -ne "WellKnown" } |
    Select-Object -First 1 -ExpandProperty IPAddress)
if (-not $lanIP) { $lanIP = "127.0.0.1" }

if (-not (Test-Path "certs/localhost.key")) {
    openssl req -x509 -newkey rsa:2048 -nodes `
      -keyout certs/localhost.key -out certs/localhost.crt -days 825 `
      -subj "/CN=AILASH PHOENIX LINK" `
      -addext "subjectAltName=DNS:localhost,IP:127.0.0.1,IP:$lanIP"
}
Write-Host "`nInstallation complete."
Write-Host "Start: .\run.ps1"
Write-Host "Detected LAN IP: $lanIP"
Write-Host "Default PIN: 246810 (change it before use)"
