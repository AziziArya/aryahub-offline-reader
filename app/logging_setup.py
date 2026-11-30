"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Rotating file logging. PRIVACY: user text is never logged — only lengths/counts.
"""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from . import branding
from .paths import log_dir


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    root = logging.getLogger("aryahub")
    if root.handlers:
        return root
    root.setLevel(level)
    try:
        h = RotatingFileHandler(log_dir() / "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
        h.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"))
        root.addHandler(h)
    except OSError:
        root.addHandler(logging.NullHandler())
    root.info("=" * 60)
    root.info(branding.log_banner())
    return root


def exc_summary(e: BaseException) -> str:
    """Exception type + last frame only. Deliberately omits the message, which could echo user text."""
    import traceback
    fr = traceback.extract_tb(e.__traceback__)[-1:] if e.__traceback__ else []
    where = f" at {fr[0].filename.replace(chr(92), '/').rsplit('/', 1)[-1]}:{fr[0].lineno}" if fr else ""
    return f"{type(e).__name__}{where}"


def get(name: str) -> logging.Logger:
    return logging.getLogger(f"aryahub.{name}")
