"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Kokoro-82M (ONNX) engine — fully local. Models are read from the models/ folder;
nothing is ever downloaded at runtime.
"""
from __future__ import annotations

import os
import threading
from pathlib import Path

import numpy as np

from ..logging_setup import get
from ..paths import model_search_dirs
from .base import EngineError, ModelNotFoundError, TTSEngine, VoiceInfo

log = get("tts")

VOICES_FILE = "voices-v1.0.bin"
MODEL_CANDIDATES = ("kokoro-v1.0.onnx", "kokoro-v1.0.fp16.onnx", "kokoro-v1.0.int8.onnx")  # first match wins; delete the ones you don't want

# Curated English voices; only those present in the voices file are offered.
_ENGLISH = {
    "af_heart": "Heart — American Female", "af_bella": "Bella — American Female",
    "af_nicole": "Nicole — American Female", "af_sarah": "Sarah — American Female",
    "af_sky": "Sky — American Female", "af_nova": "Nova — American Female",
    "am_adam": "Adam — American Male", "am_michael": "Michael — American Male",
    "am_eric": "Eric — American Male", "am_liam": "Liam — American Male",
    "bf_emma": "Emma — British Female", "bf_isabella": "Isabella — British Female",
    "bf_alice": "Alice — British Female", "bm_george": "George — British Male",
    "bm_lewis": "Lewis — British Male", "bm_daniel": "Daniel — British Male",
}


def find_model_files() -> tuple[Path, Path]:
    for d in model_search_dirs():
        k = d / "kokoro"
        for base in (k, d):
            voices = base / VOICES_FILE
            if not voices.is_file():
                continue
            for name in MODEL_CANDIDATES:
                m = base / name
                if m.is_file():
                    return m, voices
    raise ModelNotFoundError("Kokoro model files not found in: " + ", ".join(str(p) for p in model_search_dirs()))


class KokoroEngine(TTSEngine):
    name = "Kokoro-82M"
    sample_rate = 24000

    def __init__(self, device: str = "auto", model: Path | None = None, threads: int | None = None) -> None:
        self._pref = device
        self._model_override = model
        self._threads = threads or int(os.environ.get("ARYAHUB_THREADS", 0)) or max(1, min(os.cpu_count() or 4, 8))
        self._k = None
        self._lock = threading.Lock()
        self._device = "CPU"
        self._voices: list[VoiceInfo] = []
        self.model_path: Path | None = None

    @property
    def device_label(self) -> str:
        return self._device

    @staticmethod
    def _providers(pref: str) -> list[str]:
        import onnxruntime as ort
        avail = ort.get_available_providers()
        gpu = [p for p in ("CUDAExecutionProvider", "DmlExecutionProvider") if p in avail]
        if pref == "cpu":
            return ["CPUExecutionProvider"]
        return gpu + ["CPUExecutionProvider"]  # auto and gpu both fall back to CPU

    def initialize(self) -> None:
        model, voices = find_model_files()
        if self._model_override:
            model = self._model_override
        self.model_path = model
        try:
            import onnxruntime as ort
            from kokoro_onnx import Kokoro

            so = ort.SessionOptions()
            so.intra_op_num_threads = self._threads
            so.log_severity_level = 3
            sess = None
            for providers in (self._providers(self._pref), ["CPUExecutionProvider"]):
                try:
                    sess = ort.InferenceSession(str(model), sess_options=so, providers=providers)
                    break
                except Exception as e:  # GPU provider failed → CPU fallback
                    log.warning("Provider %s failed (%s); falling back", providers[0], type(e).__name__)
            if sess is None:
                raise EngineError("Could not create ONNX session")
            active = sess.get_providers()[0]
            self._device = {"CUDAExecutionProvider": "GPU (CUDA)", "DmlExecutionProvider": "GPU (DirectML)"}.get(active, "CPU")
            self._k = Kokoro.from_session(sess, str(voices))
            available = set(self._k.get_voices())
        except EngineError:
            raise
        except Exception as e:
            log.exception("Kokoro initialization failed")
            raise EngineError(str(e)) from e
        self._voices = [VoiceInfo(v, lbl, "en-gb" if v.startswith("b") else "en-us")
                        for v, lbl in _ENGLISH.items() if v in available]
        if not self._voices:
            raise EngineError("No English voices found in voices file")
        log.info("Kokoro ready: model=%s device=%s threads=%d cpus=%s voices=%d", model.name, self._device,
                 self._threads, os.cpu_count(), len(self._voices))
        self.synthesize("Ready.", self._voices[0].id, 1.0)  # warm-up (first call is slow)

    def voices(self) -> list[VoiceInfo]:
        return list(self._voices)

    def synthesize(self, text: str, voice: str, speed: float) -> np.ndarray:
        if self._k is None:
            raise EngineError("Engine not initialized")
        info = next((v for v in self._voices if v.id == voice), self._voices[0] if self._voices else None)
        lang = info.lang if info else "en-us"
        with self._lock:  # one inference at a time
            samples, _sr = self._k.create(text, voice=info.id if info else voice,
                                          speed=float(min(2.0, max(0.5, speed))), lang=lang)
        return np.asarray(samples, dtype=np.float32)
