"""Shared enumerations and type aliases for video infrastructure."""

from __future__ import annotations

from enum import StrEnum
from typing import Protocol, runtime_checkable


class SampleMode(StrEnum):
    ORIGINAL = "original"
    EVERY_N = "every_n"
    TARGET_FPS = "target_fps"
    FIXED_INTERVAL = "fixed_interval"
    TIME_INTERVAL = "time_interval"
    RANDOM = "random"
    DETERMINISTIC = "deterministic"


class StreamState(StrEnum):
    IDLE = "idle"
    PLAYING = "playing"
    PAUSED = "paused"
    STOPPED = "stopped"
    CLOSED = "closed"


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    WARNINGS = "warnings"
    NOT_PRESENT = "not_present"


class VideoBackendKind(StrEnum):
    """Decoder backend identity (no OpenCV / MediaPipe)."""

    FILE_PROBE = "file_probe"
    SYNTHETIC = "synthetic"
    PYAV = "pyav"


@runtime_checkable
class SupportsFrameIndex(Protocol):
    frame_index: int
