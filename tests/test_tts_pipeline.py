"""TTS + reader pipeline tests (need the local model; run offline-guarded)."""
import time

import numpy as np
import pytest

import fake_audio
from conftest import needs_model

fake_audio.install()


@pytest.fixture(scope="module")
def engine():
    from app import offline_guard; offline_guard.install()
    from app.tts.kokoro_engine import KokoroEngine
    e = KokoroEngine("cpu"); e.initialize(); return e


@needs_model
def test_short_sentence(engine):
    a = engine.synthesize("Hello world.", engine.voices()[0].id, 1.0)
    assert a.dtype == np.float32 and 0.4 < len(a) / engine.sample_rate < 4


@needs_model
def test_speed_changes_duration(engine):
    t = "This sentence is used to compare the duration at two speeds."
    v = engine.voices()[0].id
    assert len(engine.synthesize(t, v, 1.5)) < len(engine.synthesize(t, v, 0.75))


@needs_model
def test_voices_are_real(engine):
    assert len(engine.voices()) >= 4 and all(v.lang in ("en-us", "en-gb") for v in engine.voices())


def _wait(app, cond, timeout=60):
    end = time.time() + timeout
    while not cond() and time.time() < end:
        app.processEvents(); time.sleep(0.01)
    return cond()


@needs_model
def test_reader_multi_chunk_play_pause_stop(engine):
    from PySide6.QtWidgets import QApplication
    from app.audio.player import AudioPlayer
    from app.core.reader import ReaderService
    from app.utils.text_normalize import NormalizeOptions
    app = QApplication.instance() or QApplication([])
    player = AudioPlayer(engine.sample_rate)
    r = ReaderService(engine, player, lambda: (engine.voices()[0].id, 2.0), NormalizeOptions)
    assert r.read("") is False                                  # empty text
    text = " ".join(f"Sentence {i} is short and clear." for i in range(30))
    assert r.read(text)
    assert _wait(app, lambda: r.state == "reading")
    r.pause(); assert r.state == "paused"
    r.resume(); assert r.state == "reading"
    r.stop(); assert r.state == "idle"
    assert r.read("Short one. Another short one.")
    assert _wait(app, lambda: r.state == "idle" and player.core.is_idle(), 60)
