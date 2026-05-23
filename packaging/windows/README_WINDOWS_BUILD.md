# Windows Build

This bundle builds JJOYA Viewer with PyInstaller on Windows.

## Requirements

- Windows 10 or newer
- Python 3.12
- Internet access for the first dependency install

## Build

From the project root, run:

```bat
packaging\windows\build_windows.bat
```

PowerShell alternative:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\windows\build_windows.ps1
```

The built app will be here:

```text
dist\JJOYA Viewer\JJOYA Viewer.exe
```

## Notes

- The script creates `.venv-win` for Windows build dependencies.
- The output is a one-folder PyInstaller build. Keep the whole `dist\JJOYA Viewer` folder together when moving it to another PC.
- If Windows Defender or SmartScreen warns on first run, that is expected for unsigned local builds.
