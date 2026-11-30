"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Win32 clipboard access via ctypes: sequence-number change detection, full-fidelity
snapshot/restore of memory-backed formats, and Unicode text read. Windows only.
"""
from __future__ import annotations

import ctypes
import sys
import time
from dataclasses import dataclass, field

IS_WIN = sys.platform == "win32"

CF_UNICODETEXT, CF_TEXT, CF_HDROP, CF_DIB, CF_BITMAP = 13, 1, 15, 8, 2
# Handle-based / app-private formats we cannot copy as plain bytes.
_SKIP = {2, 3, 9, 14, 0x80, 0x81, 0x82, 0x83, 0x8E}
MAX_SNAPSHOT_BYTES = 64 * 1024 * 1024


class ClipboardBusy(RuntimeError):
    pass


@dataclass
class Snapshot:
    items: list[tuple[int, bytes]] = field(default_factory=list)
    lossy: bool = False


if IS_WIN:
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.OpenClipboard.argtypes = [wintypes.HWND]; user32.OpenClipboard.restype = wintypes.BOOL
    user32.CloseClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.EnumClipboardFormats.argtypes = [wintypes.UINT]; user32.EnumClipboardFormats.restype = wintypes.UINT
    user32.GetClipboardData.argtypes = [wintypes.UINT]; user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]; user32.SetClipboardData.restype = wintypes.HANDLE
    user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]; user32.IsClipboardFormatAvailable.restype = wintypes.BOOL
    user32.GetClipboardSequenceNumber.restype = wintypes.DWORD
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]; kernel32.GlobalAlloc.restype = wintypes.HANDLE
    kernel32.GlobalLock.argtypes = [wintypes.HANDLE]; kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HANDLE]; kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalSize.argtypes = [wintypes.HANDLE]; kernel32.GlobalSize.restype = ctypes.c_size_t
    kernel32.GlobalFree.argtypes = [wintypes.HANDLE]; kernel32.GlobalFree.restype = wintypes.HANDLE
    GMEM_MOVEABLE = 0x0002


def sequence_number() -> int:
    return int(user32.GetClipboardSequenceNumber()) if IS_WIN else 0


class _Open:
    """Context manager that opens the clipboard with retries (other apps may hold it)."""
    def __enter__(self):
        for _ in range(20):
            if user32.OpenClipboard(None):
                return self
            time.sleep(0.025)
        raise ClipboardBusy("clipboard busy")

    def __exit__(self, *a):
        user32.CloseClipboard()


def snapshot() -> Snapshot:
    snap = Snapshot()
    total = 0
    with _Open():
        fmt = 0
        while True:
            fmt = user32.EnumClipboardFormats(fmt)
            if fmt == 0:
                break
            if fmt in _SKIP or 0x200 <= fmt <= 0x3FF:
                snap.lossy = True
                continue
            h = user32.GetClipboardData(fmt)
            if not h:
                snap.lossy = True  # delayed rendering failed
                continue
            size = kernel32.GlobalSize(h)
            ptr = kernel32.GlobalLock(h)
            if not ptr or size == 0:
                snap.lossy = True
                continue
            try:
                total += size
                if total > MAX_SNAPSHOT_BYTES:
                    snap.lossy = True
                    break
                snap.items.append((fmt, ctypes.string_at(ptr, size)))
            finally:
                kernel32.GlobalUnlock(h)
    return snap


def restore(snap: Snapshot) -> bool:
    """Put the snapshot back. Refuses when the snapshot is lossy (never destroys data)."""
    if snap.lossy:
        return False
    with _Open():
        user32.EmptyClipboard()
        for fmt, data in snap.items:
            h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
            if not h:
                continue
            ptr = kernel32.GlobalLock(h)
            ctypes.memmove(ptr, data, len(data))
            kernel32.GlobalUnlock(h)
            if not user32.SetClipboardData(fmt, h):
                kernel32.GlobalFree(h)
    return True


def read_text() -> str | None:
    with _Open():
        if not user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return None
        h = user32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return None
        ptr = kernel32.GlobalLock(h)
        if not ptr:
            return None
        try:
            return ctypes.wstring_at(ptr)
        finally:
            kernel32.GlobalUnlock(h)


def has_non_text() -> bool:
    with _Open():
        if user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return False
        return any(user32.IsClipboardFormatAvailable(f) for f in (CF_HDROP, CF_DIB, CF_BITMAP, 17))
