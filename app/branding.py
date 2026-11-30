"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Single source of truth for product identity, attribution and copyright text.
Third-party components keep their own copyright (see THIRD_PARTY_NOTICES.txt).
"""
from __future__ import annotations

APP_NAME = "AryaHub Offline Reader"
APP_ID = "AryaHubOfflineReader"
VERSION = "1.0.0"
VERSION_TUPLE = (1, 0, 0, 0)

COMPANY = "AryaHub"
AUTHOR_EN = "Arya Azizi"
AUTHOR_FA = "آریا عزیزی"
URL = "https://aryahub.ir"
HOST = "aryahub.ir"
YEAR = 2026
YEAR_FA = "۱۴۰۵"

WATERMARK_TEXT = "AryaHub | آریا عزیزی"

# Visual identity — taken from the aryahub.ir website stylesheet.
PALETTE = {
    "bg": "#080c12", "bg2": "#0e1420", "bg3": "#141b27", "card": "#111827",
    "text": "#f1f5f9", "muted": "#64748b", "muted2": "#94a3b8",
    "accent": "#3b82f6", "accent2": "#60a5fa", "accent3": "#1d4ed8",
    "green": "#10b981", "purple": "#8b5cf6", "orange": "#f59e0b",
}


def copyright_ui(lang: str) -> str:
    """One-line UI copyright (fa/en)."""
    return f"© {YEAR_FA if lang == 'fa' else YEAR} {AUTHOR_FA} | {COMPANY}"


def copyright_lines(lang: str) -> list[str]:
    """Copyright + rights statement (no URL line)."""
    if lang == "fa":
        return [f"© {YEAR_FA} {AUTHOR_FA} | {COMPANY}", "تمامی حقوق محفوظ است."]
    return [f"© {YEAR} {AUTHOR_FA} | {COMPANY}", "All Rights Reserved."]


def copyright_full(lang: str) -> str:
    if lang == "fa":
        return f"© {YEAR_FA} {AUTHOR_FA} | {COMPANY}\nتمامی حقوق محفوظ است.\n{HOST}"
    return f"© {YEAR} {AUTHOR_FA} | {COMPANY}\nAll Rights Reserved.\n{URL}"


def log_banner() -> str:
    return f"{APP_NAME} {VERSION} — © {YEAR} {AUTHOR_EN} | {COMPANY} — {URL}"
