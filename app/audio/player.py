"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Audio playback: a hardware-independent mixer core (unit-testable) and a Qt wrapper
that drives a sounddevice OutputStream. Generation and playback are decoupled by a queue.
NOTE: seeking is not offered (audio is generated incrementally); "next passage" skips ahead.
"""
from __future__ import annotations

import threading
from collections import deque

import numpy as np
from PySide6.QtCore import QObject, QTimer, Signal

from ..logging_setup import get

log = get("audio")


class PlayerCore:
    """Thread-safe mixer: ``render(frames)`` is called from the audio callback."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._queue: deque[tuple[int, np.ndarray]] = deque()
        self._cur: np.ndarray | None = None
        self._pos = 0
        self._paused = False
        self._hold = False        # pre-buffering (slow CPUs): silent until released
        self._gain = 1.0
        self._input_done = False
        self._finished_sent = True
        self._session = 0
        self.events: deque[tuple] = deque()  # ("chunk", index) / ("finished",)

    # -- control ---------------------------------------------------------
    def reset(self, session: int) -> None:
        with self._lock:
            self._queue.clear(); self._cur = None; self._pos = 0
            self._input_done = False; self._finished_sent = False
            self._paused = False; self._hold = False; self._session = session
            self.events.clear()

    def enqueue(self, session: int, index: int, samples: np.ndarray) -> None:
        with self._lock:
            if session == self._session:
                self._queue.append((index, samples))

    def end_input(self, session: int) -> None:
        with self._lock:
            if session == self._session:
                self._input_done = True; self._hold = False

    def stop(self) -> None:
        with self._lock:
            self._queue.clear(); self._cur = None; self._input_done = True
            self._finished_sent = True; self.events.clear()

    def skip_next(self) -> None:
        with self._lock:
            self._cur = None

    def set_paused(self, paused: bool) -> None:
        self._paused = paused

    def set_hold(self, hold: bool) -> None:
        self._hold = hold

    def set_gain(self, gain: float) -> None:
        self._gain = float(max(0.0, gain))

    @property
    def paused(self) -> bool:
        return self._paused

    @property
    def holding(self) -> bool:
        return self._hold

    def queued_chunks(self) -> int:
        with self._lock:
            return len(self._queue) + (1 if self._cur is not None else 0)

    def is_idle(self) -> bool:
        with self._lock:
            return self._cur is None and not self._queue

    # -- audio thread ----------------------------------------------------
    def render(self, frames: int) -> np.ndarray:
        out = np.zeros(frames, dtype=np.float32)
        if self._paused or self._hold:
            return out
        filled = 0
        with self._lock:
            while filled < frames:
                if self._cur is None:
                    if not self._queue:
                        break
                    idx, self._cur = self._queue.popleft()
                    self._pos = 0
                    self.events.append(("chunk", idx))
                n = min(frames - filled, len(self._cur) - self._pos)
                out[filled:filled + n] = self._cur[self._pos:self._pos + n]
                filled += n; self._pos += n
                if self._pos >= len(self._cur):
                    self._cur = None
            if (self._input_done and self._cur is None and not self._queue
                    and not self._finished_sent):
                self._finished_sent = True
                self.events.append(("finished",))
        if self._gain != 1.0:
            out *= self._gain
            np.clip(out, -1.0, 1.0, out=out)
        return out


class AudioPlayer(QObject):
    chunk_started = Signal(int)
    finished = Signal()
    error = Signal(str)

    def __init__(self, sample_rate: int = 24000, parent=None) -> None:
        super().__init__(parent)
        self.sample_rate = sample_rate
        self.core = PlayerCore()
        self._stream = None
        self._timer = QTimer(self)
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._drain_events)

    # stream lifecycle ---------------------------------------------------
    def begin(self, session: int) -> bool:
        self._close_stream()
        self.core.reset(session)
        try:
            import sounddevice as sd

            def cb(outdata, frames, _t, status):
                outdata[:, 0] = self.core.render(frames)

            self._stream = sd.OutputStream(samplerate=self.sample_rate, channels=1, dtype="float32",
                                           blocksize=1024, latency=0.1, callback=cb)
            self._stream.start()
        except Exception as e:  # PortAudio missing / no device
            log.error("Audio stream failed: %s", e)
            self._stream = None
            self.error.emit(str(e))
            return False
        self._timer.start()
        return True

    def _close_stream(self) -> None:
        self._timer.stop()
        s, self._stream = self._stream, None
        if s is not None:
            try:
                s.stop(); s.close()
            except Exception:
                pass

    def _drain_events(self) -> None:
        ev = self.core.events
        while ev:
            try:
                e = ev.popleft()
            except IndexError:
                break
            if e[0] == "chunk":
                self.chunk_started.emit(e[1])
            elif e[0] == "finished":
                self._close_stream()
                self.finished.emit()

    # delegated controls -------------------------------------------------
    def enqueue(self, session, index, samples): self.core.enqueue(session, index, samples)
    def end_input(self, session): self.core.end_input(session)
    def set_hold(self, hold: bool): self.core.set_hold(hold)
    def pause(self): self.core.set_paused(True)
    def resume(self): self.core.set_paused(False)
    def skip_next(self): self.core.skip_next()
    def set_volume(self, v: float): self.core.set_gain(v)
    def queued_chunks(self) -> int: return self.core.queued_chunks()

    @property
    def holding(self) -> bool: return self.core.holding

    @property
    def paused(self) -> bool: return self.core.paused

    def stop(self) -> None:
        self.core.stop()
        self._close_stream()
