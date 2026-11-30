"""Test helper: replaces sounddevice.OutputStream with a real-time fake (no sound card needed)."""
import sys
import threading
import time
import types

import numpy as np


class FakeOutputStream:
    def __init__(self, samplerate, channels, dtype, blocksize, latency, callback, **kw):
        self.cb, self.sr, self.bs = callback, samplerate, blocksize
        self._run = False
        self.captured: list[np.ndarray] = []

    def start(self):
        self._run = True
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while self._run:
            buf = np.zeros((self.bs, 1), dtype=np.float32)
            self.cb(buf, self.bs, None, None)
            self.captured.append(buf[:, 0].copy())
            time.sleep(self.bs / self.sr / 8)  # 8x real-time to keep tests fast

    def stop(self): self._run = False
    def close(self): self._run = False


def install():
    mod = types.ModuleType("sounddevice"); mod.OutputStream = FakeOutputStream
    sys.modules["sounddevice"] = mod
