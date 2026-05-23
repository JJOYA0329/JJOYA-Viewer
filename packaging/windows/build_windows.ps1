$ErrorActionPreference = "Stop"

$root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $root

if (-not (Test-Path ".venv-win\Scripts\python.exe")) {
    py -3 -m venv .venv-win
}

& ".venv-win\Scripts\python.exe" -m pip install --upgrade pip
& ".venv-win\Scripts\python.exe" -m pip install -r "packaging\windows\requirements-windows.txt"
& ".venv-win\Scripts\python.exe" -m PyInstaller --noconfirm --clean "packaging\windows\jjoya_viewer_windows.spec"

Write-Host ""
Write-Host "Build complete:"
Write-Host "  dist\JJOYA Viewer\JJOYA Viewer.exe"
