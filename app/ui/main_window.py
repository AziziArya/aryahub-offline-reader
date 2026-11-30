"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Main window: status, text area, playback controls, voice/speed/volume, branding footer.
"""
from __future__ import annotations

import sys

from PySide6.QtCore import QEvent, QObject, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit,
                               QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QSlider,
                               QToolButton, QVBoxLayout, QKeySequenceEdit)

from .. import branding
from ..core.controller import AppController
from ..core.reader import IDLE, LOADING, PAUSED, PROCESSING, READING
from ..i18n import language, tr
from ..paths import log_dir, resource
from .widgets import StatusPill, WatermarkWidget, make_icon

_STATE_KEY = {IDLE: "ready", LOADING: "loading", PROCESSING: "processing", READING: "reading", PAUSED: "paused", "error": "error"}
_TEXT_INPUTS = (QPlainTextEdit, QLineEdit, QKeySequenceEdit, QAbstractButton, QComboBox)


def open_logs_folder() -> None:
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(log_dir())))


def card() -> QFrame:
    f = QFrame(); f.setObjectName("card"); return f


class MainWindow(QMainWindow):
    def __init__(self, ctrl: AppController, apply_theme_cb) -> None:
        super().__init__()
        self.ctrl = ctrl
        self._apply_theme_cb = apply_theme_cb
        self._tokens: dict = {}
        self._state = LOADING
        self.setWindowTitle(branding.APP_NAME)
        self.setWindowIcon(self._app_icon())
        self.resize(1000, 660); self.setMinimumSize(860, 580)
        self._build()
        self._shortcuts()
        QApplication.instance().installEventFilter(self)
        ctrl.state_changed.connect(self._on_state)
        ctrl.progress.connect(self._on_progress)
        ctrl.engine_ready.connect(self._on_engine_ready)
        ctrl.captured_text.connect(self._on_captured)
        ctrl.message.connect(self.on_message)
        ctrl.settings_changed.connect(self._sync_from_settings)
        ctrl.active_text_provider = self.current_text
        self._on_state(LOADING)

    @staticmethod
    def _app_icon():
        from PySide6.QtGui import QIcon
        return QIcon(str(resource("assets", "icons", "app_256.png")))

    # -- construction ------------------------------------------------------
    def _build(self) -> None:
        self.bg = WatermarkWidget(); self.setCentralWidget(self.bg)
        root = QVBoxLayout(self.bg); root.setContentsMargins(24, 18, 24, 12); root.setSpacing(14)

        head = QHBoxLayout(); head.setSpacing(12)
        logo = QLabel(); logo.setPixmap(QPixmap(str(resource("assets", "icons", "app_64.png"))).scaled(
            44, 44, Qt.KeepAspectRatio, Qt.SmoothTransformation)); logo.setFixedSize(44, 44)
        titles = QVBoxLayout(); titles.setSpacing(0)
        self.lbl_title = QLabel(branding.APP_NAME); self.lbl_title.setObjectName("title")
        self.lbl_sub = QLabel(); self.lbl_sub.setObjectName("muted")
        titles.addWidget(self.lbl_title); titles.addWidget(self.lbl_sub)
        self.pill = StatusPill()
        self.btn_settings = QToolButton(); self.btn_settings.clicked.connect(self.open_settings)
        self.btn_about = QToolButton(); self.btn_about.clicked.connect(self.open_about)
        for b in (self.btn_settings, self.btn_about):
            b.setCursor(Qt.PointingHandCursor); b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        head.addWidget(logo); head.addLayout(titles); head.addStretch(1)
        head.addWidget(self.pill); head.addWidget(self.btn_settings); head.addWidget(self.btn_about)
        root.addLayout(head)

        body = QHBoxLayout(); body.setSpacing(14)
        # ---- left: text + transport
        left = card(); lv = QVBoxLayout(left); lv.setContentsMargins(18, 16, 18, 16); lv.setSpacing(10)
        lh = QHBoxLayout()
        self.lbl_text = QLabel(); self.lbl_text.setObjectName("h2")
        self.lbl_count = QLabel(); self.lbl_count.setObjectName("faint")
        lh.addWidget(self.lbl_text); lh.addStretch(1); lh.addWidget(self.lbl_count)
        self.editor = QPlainTextEdit()
        self.editor.textChanged.connect(self._on_text_changed)
        self.notice = QLabel(); self.notice.setObjectName("notice"); self.notice.setWordWrap(True); self.notice.hide()
        self._notice_timer = QTimer(self); self._notice_timer.setSingleShot(True); self._notice_timer.timeout.connect(self.notice.hide)
        ctl = QHBoxLayout(); ctl.setSpacing(8)
        self.btn_restart = QPushButton(); self.btn_play = QPushButton(); self.btn_stop = QPushButton(); self.btn_next = QPushButton()
        self.btn_play.setObjectName("primary"); self.btn_play.setMinimumWidth(150)
        for b in (self.btn_restart, self.btn_play, self.btn_stop, self.btn_next):
            b.setCursor(Qt.PointingHandCursor); b.setMinimumHeight(40)
        self.btn_restart.clicked.connect(self.ctrl.restart)
        self.btn_play.clicked.connect(self._on_play)
        self.btn_stop.clicked.connect(self.ctrl.stop)
        self.btn_next.clicked.connect(self.ctrl.skip)
        ctl.addWidget(self.btn_play); ctl.addWidget(self.btn_stop); ctl.addWidget(self.btn_restart); ctl.addWidget(self.btn_next); ctl.addStretch(1)
        pr = QHBoxLayout()
        self.bar = QProgressBar(); self.bar.setTextVisible(False); self.bar.setRange(0, 1000)
        self.lbl_pass = QLabel(); self.lbl_pass.setObjectName("faint")
        pr.addWidget(self.bar, 1); pr.addWidget(self.lbl_pass)
        lv.addLayout(lh); lv.addWidget(self.editor, 1); lv.addWidget(self.notice); lv.addLayout(ctl); lv.addLayout(pr)
        body.addWidget(left, 3)

        # ---- right: voice settings
        right = card(); right.setFixedWidth(300)
        rv = QVBoxLayout(right); rv.setContentsMargins(18, 16, 18, 16); rv.setSpacing(8)
        self.lbl_voice = QLabel(); self.lbl_voice.setObjectName("h2")
        self.cmb_voice = QComboBox(); self.cmb_voice.currentIndexChanged.connect(self._voice_changed)
        self.lbl_speed = QLabel(); self.lbl_speed.setObjectName("h2"); self.val_speed = QLabel(); self.val_speed.setObjectName("chip")
        sp = QHBoxLayout(); sp.addWidget(self.lbl_speed); sp.addStretch(1); sp.addWidget(self.val_speed)
        self.sld_speed = QSlider(Qt.Horizontal); self.sld_speed.setRange(5, 20); self.sld_speed.setValue(10)
        self.sld_speed.valueChanged.connect(self._speed_changed)
        self.lbl_vol = QLabel(); self.lbl_vol.setObjectName("h2"); self.val_vol = QLabel(); self.val_vol.setObjectName("chip")
        vo = QHBoxLayout(); vo.addWidget(self.lbl_vol); vo.addStretch(1); vo.addWidget(self.val_vol)
        self.sld_vol = QSlider(Qt.Horizontal); self.sld_vol.setRange(0, 150); self.sld_vol.setValue(100)
        self.sld_vol.valueChanged.connect(self._vol_changed)
        self.lbl_hot = QLabel(); self.lbl_hot.setObjectName("h2")
        self.chip_hot = QLabel(); self.chip_hot.setObjectName("chip"); self.chip_hot.setAlignment(Qt.AlignCenter)
        self.lbl_keys = QLabel(); self.lbl_keys.setObjectName("faint"); self.lbl_keys.setWordWrap(True)
        self.lbl_engine = QLabel(); self.lbl_engine.setObjectName("faint"); self.lbl_engine.setWordWrap(True)
        for w_ in (self.lbl_voice, self.cmb_voice):
            rv.addWidget(w_)
        rv.addSpacing(8); rv.addLayout(sp); rv.addWidget(self.sld_speed)
        rv.addSpacing(8); rv.addLayout(vo); rv.addWidget(self.sld_vol)
        rv.addSpacing(8); rv.addWidget(self.lbl_hot); rv.addWidget(self.chip_hot); rv.addWidget(self.lbl_keys)
        rv.addStretch(1); rv.addWidget(self.lbl_engine)
        body.addWidget(right, 0)
        root.addLayout(body, 1)

        # ---- footer (brand + copyright)
        foot = QHBoxLayout()
        self.lbl_copy = QLabel(); self.lbl_copy.setObjectName("faint"); self.lbl_copy.setOpenExternalLinks(True)
        self.lbl_priv = QLabel(); self.lbl_priv.setObjectName("faint")
        foot.addWidget(self.lbl_copy); foot.addStretch(1); foot.addWidget(self.lbl_priv)
        root.addLayout(foot)

        self.btn_play.setEnabled(False)
        self.retranslate(); self._sync_from_settings()

    def retranslate(self) -> None:
        self.lbl_sub.setText(tr("subtitle"))
        self.btn_settings.setText(" " + tr("settings")); self.btn_about.setText(" " + tr("about"))
        self.btn_settings.setToolTip(tr("settings") + f" ({self.ctrl.settings.shortcut_settings})")
        self.btn_about.setToolTip(tr("about"))
        self.lbl_text.setText(tr("text_title"))
        self.editor.setPlaceholderText(tr("text_placeholder", hotkey=self.ctrl.settings.hotkey_read))
        self.lbl_voice.setText(tr("voice")); self.lbl_speed.setText(tr("speech_rate")); self.lbl_vol.setText(tr("volume"))
        self.lbl_hot.setText(tr("hotkey"))
        self.btn_stop.setText(" " + tr("stop")); self.btn_restart.setText(" " + tr("restart")); self.btn_next.setText(" " + tr("next"))
        self.btn_stop.setToolTip(tr("stop") + " (Esc)"); self.btn_restart.setToolTip(tr("restart")); self.btn_next.setToolTip(tr("next"))
        self.lbl_priv.setText(tr("privacy_badge"))
        d = "rtl" if language() == "fa" else "ltr"
        self.lbl_copy.setText(f"<div dir='{d}'>{branding.copyright_ui(language())} &nbsp;·&nbsp; "
                              f"<a style='color:#60a5fa;text-decoration:none' href='{branding.URL}'>{branding.HOST}</a></div>")
        self.lbl_copy.setToolTip(branding.copyright_full(language()))
        self._on_text_changed()
        self._on_state(self._state)

    # -- theming ---------------------------------------------------------
    def apply_tokens(self, tokens: dict) -> None:
        self._tokens = tokens
        self.bg.set_colors(tokens["bg"], tokens["wm"])
        self.pill.set_theme(tokens["card2"], tokens["text"], tokens["border"])
        ic = tokens["muted"]
        self.btn_settings.setIcon(make_icon("gear", ic, 22)); self.btn_about.setIcon(make_icon("info", ic, 22))
        self.btn_stop.setIcon(make_icon("stop", tokens["text"], 22)); self.btn_restart.setIcon(make_icon("restart", tokens["text"], 22))
        self.btn_next.setIcon(make_icon("next", tokens["text"], 22))
        self._refresh_play()

    def showEvent(self, e) -> None:
        super().showEvent(e)
        if sys.platform == "win32":   # dark title bar on Windows 10/11
            try:
                import ctypes
                v = ctypes.c_int(1 if self._tokens.get("dark", True) else 0)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(int(self.winId()), 20, ctypes.byref(v), 4)
            except Exception:
                pass

    # -- shortcuts / events ------------------------------------------------
    def _shortcuts(self) -> None:
        self._sc_esc = QShortcut(QKeySequence("Esc"), self, activated=self.ctrl.stop)
        self._sc_settings = QShortcut(QKeySequence(self.ctrl.settings.shortcut_settings), self, activated=self.open_settings)

    def eventFilter(self, obj: QObject, ev) -> bool:
        if ev.type() == QEvent.KeyPress and ev.key() == Qt.Key_Space and ev.modifiers() == Qt.NoModifier:
            if self.isActiveWindow() and not isinstance(QApplication.focusWidget(), _TEXT_INPUTS):
                self.ctrl.toggle_pause(); return True
        return False

    def closeEvent(self, e) -> None:
        if self.ctrl.settings.close_to_tray and getattr(self, "tray_available", False) and not getattr(self, "quitting", False):
            e.ignore(); self.hide()
        else:
            e.accept(); QApplication.quit()

    def changeEvent(self, e) -> None:
        if (e.type() == QEvent.WindowStateChange and self.isMinimized() and self.ctrl.settings.minimize_to_tray
                and getattr(self, "tray_available", False)):
            QTimer.singleShot(0, self.hide)
        super().changeEvent(e)

    # -- slots -----------------------------------------------------------
    def current_text(self) -> str:
        c = self.editor.textCursor()
        return c.selectedText().replace("\u2029", "\n") if c.hasSelection() else self.editor.toPlainText()

    def _on_text_changed(self) -> None:
        self.lbl_count.setText(tr("chars", n=len(self.editor.toPlainText())))

    def _on_play(self) -> None:
        if self._state == PAUSED: self.ctrl.resume()
        elif self._state in (READING, PROCESSING): self.ctrl.pause()
        else: self.ctrl.read_text(self.current_text())

    def _refresh_play(self) -> None:
        if self._state == PAUSED:
            self.btn_play.setText(" " + tr("resume")); self.btn_play.setIcon(make_icon("play", "#ffffff", 22))
        elif self._state in (READING, PROCESSING):
            self.btn_play.setText(" " + tr("pause")); self.btn_play.setIcon(make_icon("pause", "#ffffff", 22))
        else:
            self.btn_play.setText(" " + tr("play")); self.btn_play.setIcon(make_icon("play", "#ffffff", 22))

    def _on_state(self, state: str) -> None:
        self._state = state
        self.pill.set_state(_STATE_KEY.get(state, "ready"), tr(_STATE_KEY.get(state, "ready")) if state != LOADING else tr("loading"))
        active = state in (READING, PAUSED, PROCESSING)
        self.btn_play.setEnabled(self.ctrl.engine_ok and state != LOADING)
        self.btn_stop.setEnabled(active); self.btn_next.setEnabled(state in (READING, PAUSED))
        self.btn_restart.setEnabled(self.ctrl.engine_ok and state != LOADING)
        self._refresh_play()
        if state == IDLE:
            self.bar.setValue(0); self.lbl_pass.setText("")

    def _on_progress(self, cur: int, total: int) -> None:
        if total:
            self.bar.setValue(int(1000 * cur / total))
            self.lbl_pass.setText(tr("passage", i=cur, n=total) if cur else "")

    def _on_engine_ready(self, voices: list, info: str) -> None:
        self.cmb_voice.blockSignals(True); self.cmb_voice.clear()
        for v in voices:
            self.cmb_voice.addItem(v.label, v.id)
        i = max(0, self.cmb_voice.findData(self.ctrl.settings.voice))
        self.cmb_voice.setCurrentIndex(i); self.cmb_voice.blockSignals(False)
        if self.cmb_voice.currentData():
            self.ctrl.set_voice(self.cmb_voice.currentData())
        name, _, dev = info.partition(" · ")
        self.lbl_engine.setText(tr("engine_info", name=name, device=dev))
        self._on_state(self._state)

    def _on_captured(self, text: str) -> None:
        self.editor.blockSignals(True); self.editor.setPlainText(text); self.editor.blockSignals(False); self._on_text_changed()

    def _voice_changed(self, _i: int) -> None:
        v = self.cmb_voice.currentData()
        if v: self.ctrl.set_voice(v)

    def _speed_changed(self, v: int) -> None:
        self.val_speed.setText(f"{v / 10:.1f}x"); self.ctrl.set_speed(v / 10)

    def _vol_changed(self, v: int) -> None:
        self.val_vol.setText(f"{v}%"); self.ctrl.set_volume(v / 100)

    def _sync_from_settings(self) -> None:
        s = self.ctrl.settings
        for sld, val in ((self.sld_speed, int(round(s.speed * 10))), (self.sld_vol, int(round(s.volume * 100)))):
            sld.blockSignals(True); sld.setValue(val); sld.blockSignals(False)
        self.val_speed.setText(f"{s.speed:.1f}x"); self.val_vol.setText(f"{int(round(s.volume * 100))}%")
        i = self.cmb_voice.findData(s.voice)
        if i >= 0:
            self.cmb_voice.blockSignals(True); self.cmb_voice.setCurrentIndex(i); self.cmb_voice.blockSignals(False)
        self.chip_hot.setText(s.hotkey_read)
        self.lbl_keys.setText(tr("shortcuts", settings=s.shortcut_settings))
        if hasattr(self, "_sc_settings"):
            self._sc_settings.setKey(QKeySequence(s.shortcut_settings))
        self.editor.setPlaceholderText(tr("text_placeholder", hotkey=s.hotkey_read))
        self.btn_settings.setToolTip(tr("settings") + f" ({s.shortcut_settings})")

    # -- messages --------------------------------------------------------
    def show_notice(self, level: str, text: str) -> None:
        self.notice.setProperty("level", level); self.notice.style().unpolish(self.notice); self.notice.style().polish(self.notice)
        self.notice.setText(text); self.notice.show(); self._notice_timer.start(8000)

    def on_message(self, level: str, code: str, text: str) -> None:
        if code == "engine_init":
            box = QMessageBox(self); box.setIcon(QMessageBox.Warning)
            box.setWindowTitle(tr("err_engine_title")); box.setText(text)
            logs = box.addButton(tr("open_logs"), QMessageBox.ActionRole); box.addButton(tr("close"), QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() is logs: open_logs_folder()
        else:
            self.show_notice(level, text)

    # -- dialogs ---------------------------------------------------------
    def open_settings(self) -> None:
        from .settings_dialog import SettingsDialog
        dlg = SettingsDialog(self.ctrl, self)
        if dlg.exec():
            self._apply_theme_cb(self.ctrl.settings)

    def open_about(self) -> None:
        from .about_dialog import AboutDialog
        AboutDialog(self).exec()
