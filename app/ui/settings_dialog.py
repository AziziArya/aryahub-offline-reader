"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Settings dialog (General / Voice / Hotkey / Appearance / Text / Privacy).
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout, QKeySequenceEdit, QLabel,
                               QPushButton, QSlider, QTabWidget, QVBoxLayout, QWidget)

from .. import startup
from ..core.controller import AppController
from ..i18n import tr
from ..settings.store import ACCENTS, LANGS, THEMES

DEFAULT_HOTKEY = "Ctrl+Shift+Space"


def _page() -> tuple[QWidget, QVBoxLayout]:
    w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(20, 18, 20, 18); l.setSpacing(10)
    return w, l


def _note(text: str) -> QLabel:
    n = QLabel(text); n.setObjectName("faint"); n.setWordWrap(True); return n


def _combo(items: list[tuple[str, str]], current: str) -> QComboBox:
    c = QComboBox()
    for label, data in items:
        c.addItem(label, data)
    c.setCurrentIndex(max(0, c.findData(current)))
    return c


class SettingsDialog(QDialog):
    def __init__(self, ctrl: AppController, parent=None) -> None:
        super().__init__(parent)
        self.ctrl = ctrl
        self.s = ctrl.copy_settings()
        self.setWindowTitle(tr("settings")); self.setMinimumSize(680, 520)
        v = QVBoxLayout(self); v.setContentsMargins(18, 18, 18, 14)
        tabs = QTabWidget(); tabs.setUsesScrollButtons(False); v.addWidget(tabs, 1)

        # General
        w, l = _page()
        self.c_start = QCheckBox(tr("start_with_windows")); self.c_start.setChecked(self.s.start_with_windows)
        if not startup.supported():
            self.c_start.setEnabled(False); self.c_start.setText(f"{tr('start_with_windows')} {tr('start_dev_only')}")
        self.c_min = QCheckBox(tr("minimize_to_tray")); self.c_min.setChecked(self.s.minimize_to_tray)
        self.c_close = QCheckBox(tr("close_to_tray")); self.c_close.setChecked(self.s.close_to_tray)
        self.c_launch = QCheckBox(tr("launch_minimized")); self.c_launch.setChecked(self.s.launch_minimized)
        self.c_clip = QCheckBox(tr("restore_clipboard")); self.c_clip.setChecked(self.s.restore_clipboard)
        for c in (self.c_start, self.c_min, self.c_close, self.c_launch, self.c_clip):
            l.addWidget(c)
        l.addStretch(1); tabs.addTab(w, tr("general"))

        # Voice
        w, l = _page(); f = QFormLayout(); f.setSpacing(12)
        self.cb_voice = QComboBox()
        for vi in ctrl.engine.voices():
            self.cb_voice.addItem(vi.label, vi.id)
        self.cb_voice.setCurrentIndex(max(0, self.cb_voice.findData(self.s.voice)))
        self.sl_speed = QSlider(Qt.Horizontal); self.sl_speed.setRange(5, 20); self.sl_speed.setValue(int(round(self.s.speed * 10)))
        self.lb_speed = QLabel(f"{self.s.speed:.1f}x"); self.lb_speed.setObjectName("chip")
        self.sl_speed.valueChanged.connect(lambda x: self.lb_speed.setText(f"{x / 10:.1f}x"))
        self.sl_vol = QSlider(Qt.Horizontal); self.sl_vol.setRange(0, 150); self.sl_vol.setValue(int(round(self.s.volume * 100)))
        self.lb_vol = QLabel(f"{int(self.s.volume * 100)}%"); self.lb_vol.setObjectName("chip")
        self.sl_vol.valueChanged.connect(lambda x: self.lb_vol.setText(f"{x}%"))
        self.cb_dev = _combo([(tr("device_auto"), "auto"), (tr("device_cpu"), "cpu"), (tr("device_gpu"), "gpu")], self.s.device)
        f.addRow(tr("voice"), self.cb_voice)
        r1 = QHBoxLayout(); r1.addWidget(self.sl_speed, 1); r1.addWidget(self.lb_speed); f.addRow(tr("speech_rate"), r1)
        r2 = QHBoxLayout(); r2.addWidget(self.sl_vol, 1); r2.addWidget(self.lb_vol); f.addRow(tr("volume"), r2)
        f.addRow(tr("device"), self.cb_dev)
        l.addLayout(f); l.addWidget(_note(tr("device_note"))); l.addWidget(_note(tr("pitch_note"))); l.addStretch(1)
        tabs.addTab(w, tr("tts_tab"))

        # Hotkey
        w, l = _page(); f = QFormLayout(); f.setSpacing(12)
        self.k_read = QKeySequenceEdit(QKeySequence(self.s.hotkey_read))
        self.k_sett = QKeySequenceEdit(QKeySequence(self.s.shortcut_settings))
        for k in (self.k_read, self.k_sett):
            try: k.setMaximumSequenceLength(1)
            except AttributeError: pass
        reset = QPushButton("↺"); reset.setFixedWidth(44); reset.clicked.connect(lambda: self.k_read.setKeySequence(QKeySequence(DEFAULT_HOTKEY)))
        row = QHBoxLayout(); row.addWidget(self.k_read, 1); row.addWidget(reset)
        f.addRow(tr("read_hotkey"), row); f.addRow(tr("settings") + " (in-app)", self.k_sett)
        self.lb_hot_err = QLabel(); self.lb_hot_err.setStyleSheet("color:#ef4444"); self.lb_hot_err.setWordWrap(True)
        l.addLayout(f); l.addWidget(_note(tr("hotkey_hint"))); l.addWidget(self.lb_hot_err); l.addStretch(1)
        tabs.addTab(w, tr("hotkey_tab"))

        # Appearance
        w, l = _page(); f = QFormLayout(); f.setSpacing(12)
        self.cb_theme = _combo([(tr(f"theme_{t}"), t) for t in THEMES], self.s.theme)
        self.cb_accent = _combo([(tr(f"accent_{a}"), a) for a in ACCENTS], self.s.accent)
        self.cb_lang = _combo([(tr(f"lang_{x}"), x) for x in LANGS], self.s.language)
        f.addRow(tr("theme"), self.cb_theme); f.addRow(tr("accent"), self.cb_accent); f.addRow(tr("language"), self.cb_lang)
        l.addLayout(f); l.addWidget(_note(tr("lang_note"))); l.addStretch(1)
        tabs.addTab(w, tr("appearance"))

        # Text
        w, l = _page()
        self.c_dehy = QCheckBox(tr("dehyphenate")); self.c_dehy.setChecked(self.s.dehyphenate)
        self.c_page = QCheckBox(tr("strip_page_numbers")); self.c_page.setChecked(self.s.strip_page_numbers)
        self.c_head = QCheckBox(tr("remove_headers")); self.c_head.setChecked(self.s.remove_repeated_headers)
        for c in (self.c_dehy, self.c_page, self.c_head):
            l.addWidget(c)
        l.addStretch(1); tabs.addTab(w, tr("text_tab"))

        # Privacy
        w, l = _page()
        for k in ("privacy1", "privacy2", "privacy3"):
            lab = QLabel("✔  " + tr(k)); lab.setWordWrap(True); l.addWidget(lab)
        from .main_window import open_logs_folder
        b = QPushButton(tr("logs_folder")); b.clicked.connect(open_logs_folder); l.addSpacing(8); l.addWidget(b, 0, Qt.AlignLeft)
        l.addStretch(1); tabs.addTab(w, tr("privacy"))

        row = QHBoxLayout(); row.addStretch(1)
        cancel = QPushButton(tr("cancel")); cancel.clicked.connect(self.reject)
        ok = QPushButton(tr("ok")); ok.setObjectName("primary"); ok.setDefault(True); ok.clicked.connect(self.accept)
        row.addWidget(cancel); row.addWidget(ok); v.addLayout(row)

    def accept(self) -> None:
        spec = self.k_read.keySequence().toString(QKeySequence.PortableText)
        if spec and spec != self.ctrl.settings.hotkey_read:
            ok, msg = self.ctrl.set_hotkey(spec)
            if not ok:
                self.lb_hot_err.setText(msg); return
        s = self.s
        s.start_with_windows = self.c_start.isChecked(); s.minimize_to_tray = self.c_min.isChecked()
        s.close_to_tray = self.c_close.isChecked(); s.launch_minimized = self.c_launch.isChecked()
        s.restore_clipboard = self.c_clip.isChecked()
        s.voice = self.cb_voice.currentData() or s.voice
        s.speed = self.sl_speed.value() / 10; s.volume = self.sl_vol.value() / 100
        s.device = self.cb_dev.currentData()
        sc = self.k_sett.keySequence().toString(QKeySequence.PortableText)
        s.shortcut_settings = sc or s.shortcut_settings
        s.theme = self.cb_theme.currentData(); s.accent = self.cb_accent.currentData(); s.language = self.cb_lang.currentData()
        s.dehyphenate = self.c_dehy.isChecked(); s.strip_page_numbers = self.c_page.isChecked()
        s.remove_repeated_headers = self.c_head.isChecked()
        self.ctrl.apply_settings(s)
        super().accept()
