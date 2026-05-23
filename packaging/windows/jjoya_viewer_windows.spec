# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs, collect_submodules


ROOT = Path(SPECPATH).parents[1]

hiddenimports = (
    collect_submodules("PIL")
    + collect_submodules("pillow_heif")
    + collect_submodules("pypdfium2")
    + collect_submodules("pypdfium2_raw")
)

binaries = collect_dynamic_libs("pypdfium2_raw")
datas = (
    collect_data_files("pillow_heif")
    + collect_data_files("pypdfium2")
    + collect_data_files("pypdfium2_raw")
)

a = Analysis(
    [str(ROOT / "jv.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="JJOYA Viewer",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="JJOYA Viewer",
)
