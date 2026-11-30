"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Persistent, validated user settings (JSON in %APPDATA%/AryaHub/OfflineReader).
No reading text or history is ever stored here.
"""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from ..logging_setup import get
from ..paths import settings_dir

log = get("settings")

THEMES = ("dark", "light", "system")
ACCENTS = ("blue", "purple", "green", "orange")
DEVICES = ("auto", "cpu", "gpu")
LANGS = ("auto", "fa", "en")


@dataclass
class Settings:
    language: str = "auto"
    theme: str = "dark"
    accent: str = "blue"
    hotkey_read: str = "Ctrl+Shift+Space"
    shortcut_settings: str = "Ctrl+Shift+S"
    voice: str = "af_heart"
    speed: float = 1.0
    volume: float = 1.0
    device: str = "auto"
    start_with_windows: bool = False
    minimize_to_tray: bool = True
    close_to_tray: bool = True
    launch_minimized: bool = False
    restore_clipboard: bool = True
    dehyphenate: bool = True
    strip_page_numbers: bool = True
    remove_repeated_headers: bool = True

    def validate(self) -> "Settings":
        def pick(v, allowed, default):
            return v if v in allowed else default
        self.language = pick(self.language, LANGS, "auto")
        self.theme = pick(self.theme, THEMES, "dark")
        self.accent = pick(self.accent, ACCENTS, "blue")
        self.device = pick(self.device, DEVICES, "auto")
        self.speed = min(2.0, max(0.5, float(self.speed)))
        self.volume = min(1.5, max(0.0, float(self.volume)))
        return self


def _path() -> Path:
    return settings_dir() / "settings.json"


def load(path: Path | None = None) -> Settings:
    path = path or _path()
    s = Settings()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        known = {f.name: f.type for f in fields(Settings)}
        for k, v in data.items():
            if k in known:
                setattr(s, k, v)
        return s.validate()
    except FileNotFoundError:
        return s
    except (OSError, ValueError, TypeError) as e:
        log.warning("Settings unreadable (%s); using defaults", type(e).__name__)
        return Settings()


def save(s: Settings, path: Path | None = None) -> None:
    path = path or _path()
    tmp = path.with_suffix(".tmp")
    try:
        tmp.write_text(json.dumps(asdict(s.validate()), indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    except OSError as e:
        log.error("Could not save settings: %s", e)
