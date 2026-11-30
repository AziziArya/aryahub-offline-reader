"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Entry point.  python -m app.main [--minimized] [--selftest]
--selftest runs a headless offline check (engine + synthesis + network guard) and writes selftest.json.
"""
from __future__ import annotations

import json
import sys
import time

from . import offline_guard
offline_guard.install()          # must happen before any other import can open sockets

from . import branding, i18n  # noqa: E402
from .logging_setup import get, setup_logging  # noqa: E402
from .paths import log_dir, resource  # noqa: E402
from .settings import store  # noqa: E402

FONT_STACK = "'Vazirmatn', 'Segoe UI', Tahoma, sans-serif"


def _acquire_single_instance() -> bool:
    if sys.platform != "win32":
        return True
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.restype = ctypes.c_void_p
    h = k.CreateMutexW(None, False, "Local\\AryaHubOfflineReader_SingleInstance")
    global _MUTEX
    _MUTEX = h  # keep handle alive for the process lifetime
    return ctypes.get_last_error() != 183  # ERROR_ALREADY_EXISTS


def run_selftest() -> int:
    """Headless offline verification used for the 'run without Internet' test."""
    import socket
    from .tts.kokoro_engine import KokoroEngine
    result: dict = {"app": branding.log_banner(), "ok": False}
    try:
        try:
            socket.create_connection(("93.184.216.34", 80), 1)
            result["network_blocked"] = False
        except offline_guard.OfflineViolation:
            result["network_blocked"] = True
        eng = KokoroEngine("auto")
        t0 = time.perf_counter(); eng.initialize(); result["init_s"] = round(time.perf_counter() - t0, 2)
        result["device"] = eng.device_label; result["voices"] = [v.id for v in eng.voices()]
        t0 = time.perf_counter()
        audio = eng.synthesize("AryaHub Offline Reader self test. Speech generated locally.", eng.voices()[0].id, 1.0)
        dur = len(audio) / eng.sample_rate
        result.update(audio_s=round(dur, 2), rtf=round((time.perf_counter() - t0) / dur, 2),
                      ok=bool(dur > 1.0 and result["network_blocked"]))
    except Exception as e:  # report, never crash with a raw traceback
        result["error"] = f"{type(e).__name__}: {e}"
    (log_dir() / "selftest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    setup_logging()
    log = get("main")
    log.info("Offline guard active; argv=%s", argv)
    if "--selftest" in argv:
        return run_selftest()

    if not _acquire_single_instance():
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, f"{branding.APP_NAME} is already running (see the system tray).",
                                             branding.APP_NAME, 0x40)
        return 0

    from PySide6.QtCore import Qt, QLocale, QTimer
    from PySide6.QtGui import QFontDatabase, QIcon
    from PySide6.QtWidgets import QApplication, QMessageBox

    from .core.controller import AppController
    from .tts.kokoro_engine import KokoroEngine
    from .ui import theme
    from .ui.main_window import MainWindow, open_logs_folder
    from .ui.tray import TrayController

    app = QApplication(sys.argv[:1])
    app.setApplicationName(branding.APP_NAME); app.setOrganizationName(branding.COMPANY)
    app.setOrganizationDomain(branding.HOST); app.setApplicationVersion(branding.VERSION)
    app.setWindowIcon(QIcon(str(resource("assets", "icons", "app_256.png"))))
    app.setQuitOnLastWindowClosed(False)
    fonts = resource("assets", "fonts")
    if fonts.is_dir():  # optional bundled Vazirmatn (OFL) — loaded when present
        for f in fonts.glob("*.ttf"):
            QFontDatabase.addApplicationFont(str(f))

    settings = store.load()
    lang = settings.language if settings.language != "auto" else ("fa" if QLocale.system().name().startswith("fa") else "en")
    i18n.set_language(lang)
    app.setLayoutDirection(Qt.RightToLeft if lang == "fa" else Qt.LeftToRight)

    ctrl = AppController(settings, KokoroEngine(settings.device))
    windows: list = []

    def apply_theme(s) -> None:
        sys_dark = app.styleHints().colorScheme() == Qt.ColorScheme.Dark
        tokens = theme.resolve(s.theme, sys_dark)
        app.setStyle("Fusion")
        app.setStyleSheet(theme.qss(tokens, s.accent, lang == "fa", FONT_STACK))
        for w in windows:
            w.apply_tokens(tokens)

    win = MainWindow(ctrl, apply_theme)
    windows.append(win)
    apply_theme(settings)
    tray = TrayController(ctrl, win)

    def excepthook(et, ev, tb):
        if issubclass(et, KeyboardInterrupt):      # Ctrl+C in the launching terminal
            QTimer.singleShot(0, app.quit); return
        log.error("Unhandled exception", exc_info=(et, ev, tb))
        try:
            box = QMessageBox(win); box.setIcon(QMessageBox.Warning); box.setWindowTitle(branding.APP_NAME)
            box.setText(i18n.tr("err_generic"))
            logs = box.addButton(i18n.tr("open_logs"), QMessageBox.ActionRole); box.addButton(i18n.tr("close"), QMessageBox.RejectRole)
            box.exec()
            if box.clickedButton() is logs: open_logs_folder()
        except Exception:
            pass
    sys.excepthook = excepthook

    if not ("--minimized" in argv or settings.launch_minimized) or not tray.available:
        win.show()
    ctrl.start()
    app.aboutToQuit.connect(ctrl.shutdown)
    import signal
    signal.signal(signal.SIGINT, lambda *_: QTimer.singleShot(0, app.quit))  # clean exit on terminal Ctrl+C
    wake = QTimer(); wake.timeout.connect(lambda: None); wake.start(250)    # lets Python see the signal
    code = app.exec()
    log.info("Exit %s", code)
    return code


if __name__ == "__main__":
    sys.exit(main())
