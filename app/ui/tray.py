"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

System tray icon + menu (Read Selection / Pause / Stop / Settings / Show / Exit).
"""
from __future__ import annotations

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from .. import branding
from ..core.controller import AppController
from ..core.reader import PAUSED
from ..i18n import tr
from ..paths import resource


class TrayController:
    def __init__(self, ctrl: AppController, window) -> None:
        self.ctrl, self.window = ctrl, window
        self.available = QSystemTrayIcon.isSystemTrayAvailable()
        window.tray_available = self.available
        self.tray = QSystemTrayIcon(QIcon(str(resource("assets", "icons", "app_256.png"))))
        self.menu = QMenu()
        head = self.menu.addAction(branding.APP_NAME); head.setEnabled(False)
        self.menu.addSeparator()
        self.a_read = self.menu.addAction("▶  " + tr("read_selection"), ctrl.read_selection)
        self.a_pause = self.menu.addAction("⏸  " + tr("pause"), ctrl.toggle_pause)
        self.a_stop = self.menu.addAction("⏹  " + tr("stop"), ctrl.stop)
        self.menu.addSeparator()
        self.menu.addAction(tr("settings"), self._settings)
        self.menu.addAction(tr("show_window"), self.show_window)
        self.menu.addSeparator()
        self.menu.addAction(tr("exit"), self.quit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(lambda r: self.show_window() if r in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)
        ctrl.state_changed.connect(self._on_state)
        ctrl.message.connect(self.on_message)
        self._on_state("loading")
        if self.available:
            self.tray.show()

    def _settings(self) -> None:
        self.show_window(); self.window.open_settings()

    def show_window(self) -> None:
        self.window.showNormal(); self.window.raise_(); self.window.activateWindow()

    def quit(self) -> None:
        self.window.quitting = True
        self.ctrl.shutdown(); self.tray.hide(); QApplication.quit()

    def _on_state(self, state: str) -> None:
        key = {"idle": "ready", "loading": "loading"}.get(state, state)
        self.a_pause.setText(("▶  " + tr("resume")) if state == PAUSED else ("⏸  " + tr("pause")))
        self.tray.setToolTip(tr("tray_tip", app=branding.APP_NAME, state=tr(key)))

    def on_message(self, level: str, code: str, text: str) -> None:
        if self.available and not self.window.isVisible():
            icon = QSystemTrayIcon.Critical if level == "error" else QSystemTrayIcon.Information
            self.tray.showMessage(branding.APP_NAME, text, icon, 5000)
