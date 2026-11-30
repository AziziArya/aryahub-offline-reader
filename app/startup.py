"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

"Start with Windows" via the per-user Run key (visible, reversible, no hidden persistence).
"""
from __future__ import annotations

import sys

from . import branding
from .paths import is_frozen

_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def supported() -> bool:
    return sys.platform == "win32" and is_frozen()


def set_enabled(enabled: bool) -> bool:
    if not supported():
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _KEY, 0, winreg.KEY_SET_VALUE) as k:
            if enabled:
                winreg.SetValueEx(k, branding.APP_ID, 0, winreg.REG_SZ, f'"{sys.executable}" --minimized')
            else:
                try:
                    winreg.DeleteValue(k, branding.APP_ID)
                except FileNotFoundError:
                    pass
        return True
    except OSError:
        return False
