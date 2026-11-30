import socket

import pytest

from app import offline_guard
from app.hotkeys.win_hotkey import MOD_CONTROL, MOD_SHIFT, parse_hotkey
from app.settings import store


def test_settings_roundtrip_and_clamp(tmp_path):
    p = tmp_path / "s.json"
    s = store.Settings(speed=9, volume=-3, theme="neon", hotkey_read="Ctrl+Alt+R")
    store.save(s, p)
    r = store.load(p)
    assert (r.speed, r.volume, r.theme, r.hotkey_read) == (2.0, 0.0, "dark", "Ctrl+Alt+R")


def test_settings_corrupt_file_falls_back(tmp_path):
    p = tmp_path / "s.json"; p.write_text("{not json")
    assert store.load(p).hotkey_read == "Ctrl+Shift+Space"


def test_hotkey_parse():
    assert parse_hotkey("Ctrl+Shift+Space") == (MOD_CONTROL | MOD_SHIFT, 0x20)
    assert parse_hotkey("Alt+F9")[1] == 0x78


@pytest.mark.parametrize("bad", ["", "Space", "Ctrl", "Ctrl+Shift", "Ctrl+A+B", "Ctrl+£"])
def test_hotkey_invalid(bad):
    with pytest.raises(ValueError):
        parse_hotkey(bad)


def test_offline_guard_blocks_remote():
    offline_guard.install()
    with pytest.raises(offline_guard.OfflineViolation):
        socket.create_connection(("93.184.216.34", 80), 1)
    with pytest.raises(offline_guard.OfflineViolation):
        socket.getaddrinfo("example.com", 80)


def test_exc_summary_never_contains_message():
    from app.logging_setup import exc_summary
    try:
        raise ValueError("SECRET USER TEXT")
    except ValueError as e:
        out = exc_summary(e)
    assert "SECRET" not in out and out.startswith("ValueError at ")
