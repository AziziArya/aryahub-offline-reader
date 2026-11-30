"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Design system for the desktop app: colour tokens (derived from the aryahub.ir palette) and QSS.
"""
from __future__ import annotations

from ..branding import PALETTE as P
from ..paths import resource

ACCENTS = {  # (main, light, dark)
    "blue": (P["accent"], P["accent2"], P["accent3"]),
    "purple": (P["purple"], "#a78bfa", "#6d28d9"),
    "green": (P["green"], "#34d399", "#047857"),
    "orange": (P["orange"], "#fbbf24", "#b45309"),
}

DARK = dict(bg=P["bg"], surface=P["bg2"], card=P["card"], card2=P["bg3"], border="#1f2937",
            text=P["text"], muted=P["muted2"], faint=P["muted"], wm="#ffffff")
LIGHT = dict(bg="#f4f6fb", surface="#ffffff", card="#ffffff", card2="#eef2f9", border="#d9e0ee",
             text="#0f172a", muted="#475569", faint="#94a3b8", wm="#0f172a")


def resolve(theme: str, system_dark: bool) -> dict:
    dark = theme == "dark" or (theme == "system" and system_dark)
    t = dict(DARK if dark else LIGHT)
    t["dark"] = dark
    return t


def qss(t: dict, accent: str, rtl: bool, font_family: str) -> str:
    a, a2, a3 = ACCENTS.get(accent, ACCENTS["blue"])
    check = resource("assets", "icons", "check.png").as_posix()
    return f"""
* {{ font-family: {font_family}; font-size: 10.5pt; }}
QWidget {{ color: {t['text']}; }}
QMainWindow, QDialog {{ background: {t['bg']}; }}
QFrame#card {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 16px; }}
QLabel {{ background: transparent; }}
QLabel#title {{ font-size: 15pt; font-weight: 700; }}
QLabel#h2 {{ font-size: 11pt; font-weight: 600; }}
QLabel#muted {{ color: {t['muted']}; font-size: 9.5pt; }}
QLabel#faint {{ color: {t['faint']}; font-size: 9pt; }}
QLabel#chip {{ background: {t['card2']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 3px 10px; color: {a2}; font-family: Consolas, 'Space Mono', monospace; }}
QLabel#notice {{ background: {t['card2']}; border: 1px solid {a}; border-radius: 10px; padding: 8px 12px; }}
QLabel#notice[level="error"] {{ border-color: #ef4444; }}
QLabel#notice[level="warn"] {{ border-color: {P['orange']}; }}
QPushButton {{ background: {t['card2']}; border: 1px solid {t['border']}; border-radius: 10px; padding: 8px 16px; }}
QPushButton:hover {{ border-color: {a}; }}
QPushButton:pressed {{ background: {t['border']}; }}
QPushButton:focus {{ border: 1px solid {a2}; }}
QPushButton:disabled {{ color: {t['faint']}; }}
QPushButton#primary {{ background: {a}; border-color: {a}; color: white; font-weight: 600; }}
QPushButton#primary:hover {{ background: {a3}; border-color: {a3}; }}
QPushButton#primary:disabled {{ background: {t['border']}; border-color: {t['border']}; color: {t['faint']}; }}
QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 10px; padding: 6px 10px; color: {t['muted']}; }}
QToolButton:hover {{ background: {t['card2']}; color: {t['text']}; }}
QToolButton:focus {{ border: 1px solid {a2}; }}
QPlainTextEdit {{ background: {t['card2']}; border: 1px solid {t['border']}; border-radius: 12px; padding: 12px; selection-background-color: {a}; selection-color: white; font-size: 11.5pt; }}
QPlainTextEdit:focus {{ border: 1px solid {a}; }}
QComboBox {{ background: {t['card2']}; border: 1px solid {t['border']}; border-radius: 10px; padding: 7px 12px; }}
QComboBox:hover, QComboBox:focus {{ border-color: {a}; }}
QComboBox QAbstractItemView {{ background: {t['card']}; border: 1px solid {t['border']}; selection-background-color: {a}; selection-color: white; outline: 0; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QSlider::groove:horizontal {{ height: 6px; background: {t['border']}; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: {a}; border-radius: 3px; }}
QSlider::handle:horizontal {{ background: white; border: 2px solid {a}; width: 14px; height: 14px; margin: -6px 0; border-radius: 9px; }}
QSlider::handle:horizontal:focus {{ border-color: {a2}; }}
QProgressBar {{ background: {t['border']}; border: none; border-radius: 3px; max-height: 6px; min-height: 6px; }}
QProgressBar::chunk {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {a3}, stop:1 {a2}); border-radius: 3px; }}
QCheckBox {{ spacing: 10px; padding: 4px 0; }}
QCheckBox::indicator {{ width: 18px; height: 18px; border-radius: 5px; border: 1px solid {t['border']}; background: {t['card2']}; }}
QCheckBox::indicator:checked {{ background: {a}; border-color: {a}; image: url({check}); }}
QCheckBox::indicator:focus {{ border-color: {a2}; }}
QTabWidget::pane {{ border: 1px solid {t['border']}; border-radius: 12px; background: {t['card']}; top: -1px; }}
QTabBar::tab {{ background: transparent; padding: 9px 12px; margin: 0 2px; color: {t['muted']}; border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {t['text']}; border-bottom: 2px solid {a}; }}
QTabBar::tab:hover {{ color: {t['text']}; }}
QKeySequenceEdit, QLineEdit {{ background: {t['card2']}; border: 1px solid {t['border']}; border-radius: 10px; padding: 7px 12px; }}
QKeySequenceEdit:focus, QLineEdit:focus {{ border-color: {a}; }}
QMenu {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 10px; padding: 6px; }}
QMenu::item {{ padding: 7px 22px; border-radius: 6px; }}
QMenu::item:selected {{ background: {a}; color: white; }}
QMenu::separator {{ height: 1px; background: {t['border']}; margin: 5px 8px; }}
QToolTip {{ background: {t['card']}; color: {t['text']}; border: 1px solid {a}; padding: 5px 8px; }}
QMessageBox {{ background: {t['bg']}; }}
"""
