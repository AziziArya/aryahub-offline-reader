"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

TTS engine abstraction so the engine can be swapped without touching UI/audio code.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np


class EngineError(RuntimeError):
    """Base class for engine problems (shown to the user as a friendly message)."""


class ModelNotFoundError(EngineError):
    pass


@dataclass(frozen=True)
class VoiceInfo:
    id: str
    label: str
    lang: str  # e.g. "en-us" / "en-gb"


class TTSEngine(ABC):
    name: str = "engine"
    sample_rate: int = 24000

    @abstractmethod
    def initialize(self) -> None: ...

    @abstractmethod
    def voices(self) -> list[VoiceInfo]: ...

    @abstractmethod
    def synthesize(self, text: str, voice: str, speed: float) -> np.ndarray:
        """Return mono float32 samples at ``sample_rate``."""

    @property
    @abstractmethod
    def device_label(self) -> str: ...
