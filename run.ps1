param([string]$Pin = $env:PHOENIX_PIN)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path ".venv/Scripts/python.exe")) { throw "Run .\install.ps1 first." }
if (-not $Pin) { $Pin = "246810" }
$env:PHOENIX_PIN = $Pin
New-Item -ItemType Directory -Force logs | Out-Null
$proc = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "app.py" -PassThru -RedirectStandardOutput "logs/server.log" -RedirectStandardError "logs/server-error.log"
Set-Content -Path "phoenix.pid" -Value $proc.Id
$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" } | Select-Object -First 1 -ExpandProperty IPAddress)
Write-Host "AILASH PHOENIX LINK: https://${ip}:8765"
Write-Host "Dashboard PIN: $Pin"
