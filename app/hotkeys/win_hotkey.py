"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Global hotkeys through the documented Win32 RegisterHotKey API (no keyboard hook).
A dedicated thread owns the registrations and the message loop; registration changes
are marshalled to it. Conflicts are detected via ERROR_HOTKEY_ALREADY_REGISTERED (1409).
"""
from __future__ import annotations

import ctypes
import queue
import sys
import threading
from typing import Callable

from ..logging_setup import get

log = get("hotkey")
IS_WIN = sys.platform == "win32"

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x8, 0x4000
WM_HOTKEY, WM_APP = 0x0312, 0x8000
ERROR_HOTKEY_ALREADY_REGISTERED = 1409

_NAMED = {"space": 0x20, "return": 0x0D, "enter": 0x0D, "tab": 0x09, "backspace": 0x08, "insert": 0x2D,
          "ins": 0x2D, "del": 0x2E, "delete": 0x2E, "home": 0x24, "end": 0x23, "pgup": 0x21, "pgdown": 0x22,
          "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27, "esc": 0x1B, "escape": 0x1B}
_MODS = {"ctrl": MOD_CONTROL, "control": MOD_CONTROL, "shift": MOD_SHIFT, "alt": MOD_ALT,
         "meta": MOD_WIN, "win": MOD_WIN}


def parse_hotkey(spec: str) -> tuple[int, int]:
    """'Ctrl+Shift+Space' → (modifiers, virtual-key). Raises ValueError if invalid."""
    mods, vk = 0, 0
    for part in [p.strip() for p in (spec or "").split("+") if p.strip()]:
        low = part.lower()
        if low in _MODS:
            mods |= _MODS[low]
        elif vk:
            raise ValueError("more than one key")
        elif low in _NAMED:
            vk = _NAMED[low]
        elif len(low) == 1 and (low.isalpha() or low.isdigit()):
            vk = ord(low.upper())
        elif low.startswith("f") and low[1:].isdigit() and 1 <= int(low[1:]) <= 24:
            vk = 0x70 + int(low[1:]) - 1
        else:
            raise ValueError(f"unsupported key {part!r}")
    if not vk or not (mods & (MOD_CONTROL | MOD_ALT | MOD_SHIFT | MOD_WIN)):
        raise ValueError("needs a modifier and a key")
    return mods, vk


if IS_WIN:
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.RegisterHotKey.restype = wintypes.BOOL
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = ctypes.c_int
    user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostThreadMessageW.restype = wintypes.BOOL
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD


class HotkeyManager:
    """Register named global hotkeys; ``on_trigger(name)`` is called from the hotkey thread."""

    def __init__(self, on_trigger: Callable[[str], None]) -> None:
        self._cb = on_trigger
        self._thread: threading.Thread | None = None
        self._tid = 0
        self._ready = threading.Event()
        self._cmds: "queue.Queue[tuple]" = queue.Queue()
        self._ids: dict[str, int] = {}
        self._next = 1
        self._by_id: dict[int, str] = {}

    def _ensure(self) -> bool:
        if not IS_WIN:
            return False
        if self._thread is None:
            self._thread = threading.Thread(target=self._loop, name="hotkeys", daemon=True)
            self._thread.start()
            self._ready.wait(3)
        return True

    def _loop(self) -> None:
        self._tid = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # create the thread message queue
        self._ready.set()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                name = self._by_id.get(int(msg.wParam))
                if name:
                    try:
                        self._cb(name)
                    except Exception:
                        log.exception("hotkey callback failed")
            elif msg.message == WM_APP:
                while not self._cmds.empty():
                    fn, box, evt = self._cmds.get()
                    try:
                        box.append(fn())
                    except Exception as e:  # pragma: no cover
                        box.append(e)
                    evt.set()
        for hid in list(self._by_id):
            user32.UnregisterHotKey(None, hid)

    def _call(self, fn):
        box: list = []
        evt = threading.Event()
        self._cmds.put((fn, box, evt))
        user32.PostThreadMessageW(self._tid, WM_APP, 0, 0)
        evt.wait(3)
        return box[0] if box else (False, "timeout")

    def register(self, name: str, spec: str) -> tuple[bool, str]:
        """Returns (ok, reason) with reason in {'', 'invalid', 'conflict', 'unsupported', 'error'}."""
        try:
            mods, vk = parse_hotkey(spec)
        except ValueError:
            return False, "invalid"
        if not self._ensure():
            return False, "unsupported"

        def do():
            old = self._ids.pop(name, None)
            if old is not None:
                user32.UnregisterHotKey(None, old); self._by_id.pop(old, None)
            hid = self._next; self._next += 1
            if user32.RegisterHotKey(None, hid, mods | MOD_NOREPEAT, vk):
                self._ids[name] = hid; self._by_id[hid] = name
                return True, ""
            err = ctypes.get_last_error()
            log.warning("RegisterHotKey(%s) failed: %d", spec, err)
            return False, "conflict" if err == ERROR_HOTKEY_ALREADY_REGISTERED else "error"
        res = self._call(do)
        return res if isinstance(res, tuple) else (False, "error")

    def unregister(self, name: str) -> None:
        if self._thread and name in self._ids:
            def do():
                hid = self._ids.pop(name, None)
                if hid is not None:
                    user32.UnregisterHotKey(None, hid); self._by_id.pop(hid, None)
                return True, ""
            self._call(do)

    def shutdown(self) -> None:
        if IS_WIN and self._thread and self._tid:
            user32.PostThreadMessageW(self._tid, 0x0012, 0, 0)  # WM_QUIT
            self._thread.join(1.5)
            self._thread = None
