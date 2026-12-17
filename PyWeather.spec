# -*- mode: python ; coding: utf-8 -*-
# PyInstaller build for PyWeather: a single windowed PyWeather.exe (or PyWeather.app on macOS).
# Run it through a build script:  build.bat exe, .\build.ps1 exe or ./build.sh exe
# or directly:                        pyinstaller --noconfirm --clean PyWeather.spec
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH)
ICON = ROOT / "icon.ico"

# The app looks for its icon next to main.py
datas = [(str(ICON), ".")]
binaries = []
hiddenimports = []
# Parts of flet the app never uses, which need extra packages (pytest, cryptography, flet-web)
UNUSED_MODULES = ("flet.testing", "flet.pytest_plugin", "flet.security", "flet.fastapi")

# Flet loads some of its modules dynamically, so bundle the packages whole
for package in ("flet", "flet_desktop", "flet_charts"):
    package_datas, package_binaries, package_hiddenimports = collect_all(
        package, filter_submodules=lambda name: not name.startswith(UNUSED_MODULES)
    )
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports


a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[*UNUSED_MODULES, "pytest"],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="PyWeather",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=[str(ICON)],
)

# On macOS, also wrap the executable in a PyWeather.app bundle
# (Pillow converts icon.ico to the .icns format macOS needs)
if sys.platform == "darwin":
    app = BUNDLE(
        exe,
        name="PyWeather.app",
        icon=str(ICON),
        bundle_identifier=None,
    )
