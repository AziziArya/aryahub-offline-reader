# -*- mode: python ; coding: utf-8 -*-
# AryaHub Offline Reader — PyInstaller spec (onedir). Copyright © 2026 Arya Azizi | AryaHub — https://aryahub.ir
# Models are NOT embedded: build.py copies them next to the EXE (models/kokoro/...).
from pathlib import Path
from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH)
datas, binaries, hiddenimports = [], [], []
for pkg in ("kokoro_onnx", "espeakng_loader", "phonemizer", "language_tags", "segments", "csvw", "onnxruntime"):
    try:
        d, b, h = collect_all(pkg)
        datas += d; binaries += b; hiddenimports += h
    except Exception as e:  # optional transitive package not installed
        print("spec: skipping", pkg, e)

datas += [(str(ROOT / "assets"), "assets"), (str(ROOT / "config"), "config")]

EXCLUDES = ["tkinter", "matplotlib", "pandas", "scipy", "torch", "tensorflow", "IPython", "pytest",
            "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtQml", "PySide6.QtQuick",
            "PySide6.Qt3DCore", "PySide6.QtNetwork", "PySide6.QtSql", "PySide6.QtMultimedia"]

a = Analysis([str(ROOT / "main.py")], pathex=[str(ROOT)], binaries=binaries, datas=datas,
             hiddenimports=hiddenimports, excludes=EXCLUDES, noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="AryaHubOfflineReader",
          console=False, icon=str(ROOT / "assets" / "icons" / "app.ico"),
          version=str(ROOT / "build" / "version_info.txt"), upx=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="AryaHubOfflineReader")
