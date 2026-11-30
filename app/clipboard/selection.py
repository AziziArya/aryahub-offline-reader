"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Capture the user's current text selection in ANY application:
snapshot clipboard → wait for hotkey modifiers to be released → send Ctrl+C →
detect change by clipboard sequence number → read text → restore clipboard.
Only the single Ctrl+C keystroke is synthesized; no hooks, no key logging.
"""
from __future__ import annotations

import ctypes
import sys
import time
from dataclasses import dataclass

from ..logging_setup import get

log = get("selection")
IS_WIN = sys.platform == "win32"

OK, NO_SELECTION, NON_TEXT, KEYS_HELD, BUSY, UNSUPPORTED = (
    "ok", "no_selection", "non_text", "keys_held", "busy", "unsupported")


@dataclass
class CaptureResult:
    status: str
    text: str = ""


if IS_WIN:
    from ctypes import wintypes
    from . import win_clipboard as cb

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    ULONG_PTR = ctypes.c_size_t
    INPUT_KEYBOARD, KEYEVENTF_KEYUP = 1, 0x0002
    VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN, VK_C, VK_INSERT = 0x10, 0x11, 0x12, 0x5B, 0x5C, 0x43, 0x2D
    KEYEVENTF_EXTENDEDKEY = 0x0001
    # Terminals turn a synthetic Ctrl+C into SIGINT (KeyboardInterrupt) — use Ctrl+Insert there.
    CONSOLE_CLASSES = {"ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS", "mintty", "VirtualConsoleClass"}

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]

    class _U(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]

    class INPUT(ctypes.Structure):
        _anonymous_ = ("u",)
        _fields_ = [("type", wintypes.DWORD), ("u", _U)]

    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = wintypes.UINT
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]; user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]; user32.MapVirtualKeyW.restype = wintypes.UINT

    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]

    def _foreground_class() -> str:
        buf = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(user32.GetForegroundWindow(), buf, 256)
        return buf.value

    def _key(vk: int, up: bool) -> INPUT:
        i = INPUT(type=INPUT_KEYBOARD)
        flags = (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if vk == VK_INSERT else 0)
        i.ki = KEYBDINPUT(vk, user32.MapVirtualKeyW(vk, 0), flags, 0, 0)
        return i

    def _send_copy(use_insert: bool) -> None:
        k = VK_INSERT if use_insert else VK_C
        seq = (INPUT * 4)(_key(VK_CONTROL, False), _key(k, False), _key(k, True), _key(VK_CONTROL, True))
        user32.SendInput(4, seq, ctypes.sizeof(INPUT))

    def _modifiers_down() -> bool:
        return any(user32.GetAsyncKeyState(k) & 0x8000 for k in (VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN))

    def _wait_modifiers_released(timeout: float) -> bool:
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if not _modifiers_down():
                return True
            time.sleep(0.01)
        return not _modifiers_down()


def capture_selection(restore_clipboard: bool = True, timeout: float = 1.0) -> CaptureResult:
    if not IS_WIN:
        return CaptureResult(UNSUPPORTED)
    try:
        snap = cb.snapshot()
        seq0 = cb.sequence_number()
        if not _wait_modifiers_released(1.5):
            return CaptureResult(KEYS_HELD)
        time.sleep(0.03)
        in_console = _foreground_class() in CONSOLE_CLASSES
        for use_insert in ((True,) if in_console else (False, True)):   # Ctrl+C, then Ctrl+Insert fallback
            _send_copy(use_insert)
            end = time.monotonic() + (timeout if not use_insert or in_console else 0.5)
            while cb.sequence_number() == seq0 and time.monotonic() < end:
                time.sleep(0.015)
            if cb.sequence_number() != seq0:
                break
        if cb.sequence_number() == seq0:
            return CaptureResult(NO_SELECTION)
        time.sleep(0.03)
        text = cb.read_text()
        if text is None:
            nontext = cb.has_non_text()
            if restore_clipboard:
                cb.restore(snap)
            return CaptureResult(NON_TEXT if nontext else NO_SELECTION)
        if restore_clipboard:
            if not cb.restore(snap):
                log.info("Clipboard not restored (previous content had non-copyable formats)")
        log.info("Selection captured: %d chars", len(text))
        return CaptureResult(OK, text)
    except cb.ClipboardBusy:
        return CaptureResult(BUSY)
    except Exception:
        log.exception("Selection capture failed")
        return CaptureResult(BUSY)
