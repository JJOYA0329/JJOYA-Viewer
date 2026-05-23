@echo off
setlocal

cd /d "%~dp0\..\.."

if not exist ".venv-win\Scripts\python.exe" (
    py -3 -m venv .venv-win
    if errorlevel 1 exit /b 1
)

call ".venv-win\Scripts\activate.bat"
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1

python -m pip install -r "packaging\windows\requirements-windows.txt"
if errorlevel 1 exit /b 1

python -m PyInstaller --noconfirm --clean "packaging\windows\jjoya_viewer_windows.spec"
if errorlevel 1 exit /b 1

echo.
echo Build complete:
echo   dist\JJOYA Viewer\JJOYA Viewer.exe
echo.
endlocal
