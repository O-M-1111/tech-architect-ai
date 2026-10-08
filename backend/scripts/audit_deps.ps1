# Dependency vulnerability scan (Windows). Reports findings; does NOT auto-patch.
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path) | Out-Null
Set-Location ..

New-Item -ItemType Directory -Force -Path audit | Out-Null

Write-Host "---- pip-audit ----"
pip-audit --requirement requirements.txt
