import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pytest


def _model_present() -> bool:
    try:
        from app.tts.kokoro_engine import find_model_files
        find_model_files(); return True
    except Exception:
        return False


needs_model = pytest.mark.skipif(not _model_present(), reason="local Kokoro model not installed")
windows_only = pytest.mark.skipif(sys.platform != "win32", reason="Windows-only")
