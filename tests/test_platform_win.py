"""Windows-only tests (clipboard, hotkey registration/conflict). Skipped elsewhere."""
import time

from conftest import windows_only


@windows_only
def test_clipboard_roundtrip_unicode_and_long():
    from app.clipboard import win_clipboard as cb
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    for text in ("hello", "héllo — 你好 ☃", "x" * 200_000):
        app.clipboard().setText(text); time.sleep(0.05)
        assert cb.read_text() == text


@windows_only
def test_clipboard_snapshot_restore():
    from app.clipboard import win_clipboard as cb
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    app.clipboard().setText("original"); time.sleep(0.05)
    snap = cb.snapshot(); app.clipboard().setText("other"); time.sleep(0.05)
    assert cb.restore(snap) and cb.read_text() == "original"


@windows_only
def test_empty_clipboard_returns_none():
    from app.clipboard import win_clipboard as cb
    with cb._Open():
        cb.user32.EmptyClipboard()
    assert cb.read_text() is None


@windows_only
def test_hotkey_register_unregister_conflict():
    from app.hotkeys.win_hotkey import HotkeyManager
    a, b = HotkeyManager(lambda n: None), HotkeyManager(lambda n: None)
    try:
        assert a.register("t", "Ctrl+Alt+Shift+F11") == (True, "")
        ok, why = b.register("t", "Ctrl+Alt+Shift+F11")
        assert not ok and why == "conflict"
        a.unregister("t")
        assert b.register("t", "Ctrl+Alt+Shift+F11")[0]
        assert a.register("bad", "nonsense") == (False, "invalid")
    finally:
        a.shutdown(); b.shutdown()
