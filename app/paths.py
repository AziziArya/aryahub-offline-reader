"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Path resolution that works from source, PyInstaller onedir and the installer.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from .branding import COMPANY

PRODUCT_DIR = "OfflineReader"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_dir() -> Path:
    """Folder that contains the EXE (frozen) or the project root (source)."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bundle_dir() -> Path:
    """Folder holding PyInstaller-bundled resources (``_internal``) or project root."""
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS", app_dir()))
    return app_dir()


def resource(*parts: str) -> Path:
    """Read-only bundled resource (icons, branding, fonts, config)."""
    for base in (bundle_dir(), app_dir()):
        p = base.joinpath(*parts)
        if p.exists():
            return p
    return bundle_dir().joinpath(*parts)


def _user_root(kind: str) -> Path:
    var = "APPDATA" if kind == "roaming" else "LOCALAPPDATA"
    base = os.environ.get(var)
    root = Path(base) if base else Path.home() / ".local" / "share"
    return root / COMPANY / PRODUCT_DIR


def settings_dir() -> Path:
    p = _user_root("roaming")
    p.mkdir(parents=True, exist_ok=True)
    return p


def log_dir() -> Path:
    p = _user_root("local") / "logs"
    p.mkdir(parents=True, exist_ok=True)
    return p


def model_search_dirs() -> list[Path]:
    """Ordered candidates for the local voice model folder (no downloads, ever)."""
    out: list[Path] = []
    env = os.environ.get("ARYAHUB_MODELS_DIR")
    if env:
        out.append(Path(env))
    out += [app_dir() / "models", bundle_dir() / "models", _user_root("local") / "models"]
    seen, uniq = set(), []
    for p in out:
        if str(p) not in seen:
            seen.add(str(p)); uniq.append(p)
    return uniq
