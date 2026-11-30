"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

AppController: wires settings, TTS engine, reader, hotkey and selection capture.
Contains no widgets — the UI only talks to this object.
"""
from __future__ import annotations

import threading
from dataclasses import replace
from typing import Callable

from PySide6.QtCore import QObject, Signal, Slot

from .. import startup
from ..audio.player import AudioPlayer
from ..clipboard import selection
from ..hotkeys.win_hotkey import HotkeyManager
from ..i18n import tr
from ..logging_setup import get
from ..settings import store
from ..settings.store import Settings
from ..tts.base import TTSEngine
from ..utils.text_normalize import NormalizeOptions
from .reader import IDLE, ReaderService

log = get("controller")


class AppController(QObject):
    state_changed = Signal(str)
    progress = Signal(int, int)
    # level ("info"|"warn"|"error"), code, message (already translated, no user text)
    message = Signal(str, str, str)
    engine_ready = Signal(list, str)       # voices, "Kokoro-82M · CPU"
    settings_changed = Signal()
    captured_text = Signal(str)            # selection text to show in the editor
    _selection_done = Signal(object)
    _engine_done = Signal(object)

    def __init__(self, settings: Settings, engine: TTSEngine, parent=None) -> None:
        super().__init__(parent)
        self.settings = settings
        self.engine = engine
        self.player = AudioPlayer(engine.sample_rate, self)
        self.player.set_volume(settings.volume)
        self.reader = ReaderService(engine, self.player, lambda: (self.settings.voice, self.settings.speed),
                                    self._norm_opts, self)
        self.reader.state_changed.connect(self.state_changed)
        self.reader.progress.connect(self.progress)
        self.reader.failed.connect(self._on_reader_failed)
        self.hotkeys = HotkeyManager(self._on_hotkey)
        self.active_text_provider: Callable[[], str] | None = None  # set by the window
        self.engine_ok = False
        self._last_text = ""   # RAM only, never persisted or logged
        self._capturing = False
        self._selection_done.connect(self._on_selection)
        self._engine_done.connect(self._on_engine_done)

    # -- lifecycle -------------------------------------------------------
    def start(self) -> None:
        self.reader.set_loading()
        threading.Thread(target=self._init_engine, name="engine-init", daemon=True).start()
        ok, why = self.hotkeys.register("read", self.settings.hotkey_read)
        if not ok:
            self.message.emit("warn", "hotkey", tr("err_hotkey_startup", hotkey=self.settings.hotkey_read)
                              if why != "unsupported" else "Global hotkeys require Windows.")

    def _init_engine(self) -> None:
        try:
            self.engine.initialize()
            self._engine_done.emit(None)
        except Exception as e:
            log.error("Engine init failed: %s", type(e).__name__)
            self._engine_done.emit(e)

    def _on_engine_done(self, err) -> None:
        if err is None:
            self.engine_ok = True
            self.reader.set_ready()
            self.engine_ready.emit(self.engine.voices(), f"{self.engine.name} · {self.engine.device_label}")
        else:
            self.reader.set_ready()
            self.message.emit("error", "engine_init", tr("err_engine"))

    def shutdown(self) -> None:
        self.reader.shutdown()
        self.hotkeys.shutdown()

    # -- reading ---------------------------------------------------------
    def _norm_opts(self) -> NormalizeOptions:
        s = self.settings
        return NormalizeOptions(s.dehyphenate, s.strip_page_numbers, s.remove_repeated_headers)

    def _guard_engine(self) -> bool:
        if not self.engine_ok:
            self.message.emit("error", "engine_init", tr("err_engine"))
            return False
        return True

    def read_text(self, text: str) -> None:
        if not self._guard_engine():
            return
        if not text.strip():
            self.message.emit("info", "no_text", tr("err_no_text"))
            return
        self._last_text = text
        self.reader.read(text)

    @Slot()
    def read_selection(self) -> None:
        """Hotkey / tray action: read the selection of the foreground application."""
        if not self._guard_engine():
            return
        from PySide6.QtWidgets import QApplication
        if self.active_text_provider and QApplication.activeWindow() is not None:
            text = self.active_text_provider()   # our own window is focused: use its editor
            if text.strip():
                self.read_text(text)
            else:
                self.message.emit("info", "no_text", tr("err_no_text"))
            return
        if self._capturing:
            return
        self._capturing = True
        restore = self.settings.restore_clipboard
        threading.Thread(target=lambda: self._selection_done.emit(selection.capture_selection(restore)),
                         name="selection", daemon=True).start()

    def _on_hotkey(self, name: str) -> None:
        if name == "read":
            self.read_selection_threadsafe()

    def read_selection_threadsafe(self) -> None:
        from PySide6.QtCore import QMetaObject, Qt
        QMetaObject.invokeMethod(self, "read_selection", Qt.QueuedConnection)

    def _on_selection(self, res) -> None:
        self._capturing = False
        if res.status == selection.OK and res.text.strip():
            self.captured_text.emit(res.text)
            self.read_text(res.text)
        elif res.status == selection.NO_SELECTION:
            if self.reader.state not in (IDLE,):      # nothing selected while active → toggle pause
                self.reader.toggle_pause()
            else:
                self.message.emit("info", "no_selection", tr("err_no_selection", hotkey=self.settings.hotkey_read))
        elif res.status == selection.NON_TEXT:
            self.message.emit("warn", "non_text", tr("err_nontext"))
        elif res.status == selection.KEYS_HELD:
            self.message.emit("info", "keys_held", tr("err_keys_held"))
        elif res.status == selection.BUSY:
            self.message.emit("warn", "busy", tr("err_busy"))
        else:
            self.message.emit("warn", "unsupported", "Selection capture requires Windows.")

    def _on_reader_failed(self, code: str, detail: str) -> None:
        self.message.emit("error", "audio" if code == "audio" else "engine",
                          tr("err_audio") if code == "audio" else tr("err_generic"))

    # -- simple actions ----------------------------------------------------
    def toggle_pause(self) -> None: self.reader.toggle_pause()
    def pause(self) -> None: self.reader.pause()
    def resume(self) -> None: self.reader.resume()
    def stop(self) -> None: self.reader.stop()
    def skip(self) -> None: self.reader.skip_next()

    def restart(self) -> None:
        if self._last_text:
            self.reader.read(self._last_text)

    # -- settings ----------------------------------------------------------
    def set_voice(self, voice: str) -> None:
        self.settings.voice = voice; store.save(self.settings)

    def set_speed(self, speed: float) -> None:
        self.settings.speed = speed; store.save(self.settings)

    def set_volume(self, vol: float) -> None:
        self.settings.volume = vol; self.player.set_volume(vol); store.save(self.settings)

    def set_hotkey(self, spec: str) -> tuple[bool, str]:
        """Try the new hotkey; on failure the previous one stays active. Returns (ok, translated error)."""
        ok, why = self.hotkeys.register("read", spec)
        if ok:
            self.settings.hotkey_read = spec; store.save(self.settings)
            self.settings_changed.emit()
            return True, ""
        self.hotkeys.register("read", self.settings.hotkey_read)
        return False, tr("err_hotkey_conflict") if why == "conflict" else tr("err_hotkey_invalid")

    def apply_settings(self, new: Settings) -> None:
        new.validate()
        old = self.settings
        new.hotkey_read = old.hotkey_read  # hotkey changes go through set_hotkey()
        self.settings = new
        self.player.set_volume(new.volume)
        if new.start_with_windows != old.start_with_windows:
            startup.set_enabled(new.start_with_windows)
        store.save(new)
        self.settings_changed.emit()

    def copy_settings(self) -> Settings:
        return replace(self.settings)
