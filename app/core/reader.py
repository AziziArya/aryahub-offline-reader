"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

ReaderService: text → normalize → chunk → background synthesis → player.
The UI thread never blocks; synthesis runs in a worker with a bounded look-ahead.
"""
from __future__ import annotations

import threading
import time
from typing import Callable

import numpy as np
from PySide6.QtCore import QObject, Signal

from ..audio.player import AudioPlayer
from ..logging_setup import exc_summary, get
from ..tts.base import EngineError, TTSEngine
from ..utils.chunking import Chunk, make_chunks
from ..utils.text_normalize import NormalizeOptions, normalize_text

log = get("reader")

IDLE, LOADING, PROCESSING, READING, PAUSED, ERROR = "idle", "loading", "processing", "reading", "paused", "error"
LOOKAHEAD = 3  # chunks generated ahead of playback


class ReaderService(QObject):
    state_changed = Signal(str)
    progress = Signal(int, int)          # current passage (1-based), total
    failed = Signal(str, str)            # code, detail (never contains user text)

    def __init__(self, engine: TTSEngine, player: AudioPlayer,
                 params: Callable[[], tuple[str, float]],
                 norm_opts: Callable[[], NormalizeOptions], parent=None) -> None:
        super().__init__(parent)
        self.engine, self.player = engine, player
        self._params, self._norm = params, norm_opts
        self._session = 0
        self._cancel = threading.Event()
        self._state = IDLE
        self._total = 0
        self.player.chunk_started.connect(self._on_chunk_started)
        self.player.finished.connect(self._on_finished)
        self.player.error.connect(lambda m: self._fail("audio", m))

    @property
    def state(self) -> str:
        return self._state

    def _set(self, s: str) -> None:
        if s != self._state:
            self._state = s
            self.state_changed.emit(s)

    def set_loading(self) -> None: self._set(LOADING)
    def set_ready(self) -> None: self._set(IDLE)

    # -- public actions --------------------------------------------------
    def read(self, text: str) -> bool:
        """Start reading ``text`` (cancels anything in progress). Returns False if nothing to read."""
        self._cancel_current()
        clean = normalize_text(text, self._norm())
        chunks = make_chunks(clean)
        log.info("Read requested: %d chars -> %d chunks", len(text), len(chunks))
        if not chunks:
            self._set(IDLE)
            return False
        self._session += 1
        session = self._session
        self._cancel = threading.Event()
        self._total = len(chunks)
        self._set(PROCESSING)
        if not self.player.begin(session):
            return False
        threading.Thread(target=self._worker, args=(session, chunks, self._cancel), daemon=True).start()
        self.progress.emit(0, self._total)
        return True

    def pause(self) -> None:
        if self._state in (READING, PROCESSING):
            self.player.pause(); self._set(PAUSED)

    def resume(self) -> None:
        if self._state == PAUSED:
            self.player.resume(); self._set(READING)

    def toggle_pause(self) -> None:
        self.resume() if self._state == PAUSED else self.pause()

    def stop(self) -> None:
        self._cancel_current()
        self._set(IDLE)

    def skip_next(self) -> None:
        if self._state in (READING, PAUSED):
            self.player.skip_next()

    def shutdown(self) -> None:
        self._cancel_current()

    # -- internals -------------------------------------------------------
    def _cancel_current(self) -> None:
        self._cancel.set()
        self._session += 1
        self.player.stop()

    def _fail(self, code: str, detail: str) -> None:
        log.error("Reader failure [%s]: %s", code, detail)
        self._cancel.set(); self.player.stop()
        self._set(ERROR)
        self.failed.emit(code, detail)
        self._set(IDLE)

    def _worker(self, session: int, chunks: list[Chunk], cancel: threading.Event) -> None:
        sr = self.engine.sample_rate
        try:
            for i, ch in enumerate(chunks):
                while self.player.queued_chunks() >= LOOKAHEAD and not cancel.is_set():
                    time.sleep(0.05)
                if cancel.is_set():
                    return
                voice, speed = self._params()
                t0 = time.perf_counter()
                audio = self.engine.synthesize(ch.text, voice, speed)
                if cancel.is_set():
                    return
                took, secs = time.perf_counter() - t0, max(len(audio) / sr, 0.01)
                if i == 0 and len(chunks) > 1 and took / secs > 0.85:
                    # Slower than real time: buffer ahead before speaking so playback isn't choppy.
                    self.player.set_hold(True)
                    log.info("Slow synthesis (RTF %.2f) — pre-buffering %d passages", took / secs, LOOKAHEAD)
                pause = np.zeros(int(sr * ch.pause_ms / 1000), dtype=np.float32)
                self.player.enqueue(session, i, np.concatenate([audio, pause]))
                if self.player.holding and self.player.queued_chunks() >= LOOKAHEAD:
                    self.player.set_hold(False)
                (log.info if i < 2 else log.debug)("chunk %d/%d: %d chars, %.2fs audio in %.2fs (RTF %.2f)", i + 1,
                    len(chunks), len(ch.text), secs, took, took / secs)
            self.player.end_input(session)
        except EngineError as e:
            if not cancel.is_set():
                self._fail("engine", str(e))
        except Exception as e:  # never leak a raw traceback to the user
            log.error("Synthesis worker crashed: %s", exc_summary(e))   # no message: it could contain text
            if not cancel.is_set():
                self._fail("engine", type(e).__name__)

    def _on_chunk_started(self, idx: int) -> None:
        if self._state in (PROCESSING, READING):
            self._set(READING)
        self.progress.emit(idx + 1, self._total)

    def _on_finished(self) -> None:
        self._set(IDLE)
        self.progress.emit(self._total, self._total)
