"""Shared enumeration types for perception."""

from __future__ import annotations

from enum import StrEnum


class HandSide(StrEnum):
    LEFT = "left"
    RIGHT = "right"
    UNKNOWN = "unknown"


class PerceptionBackendKind(StrEnum):
    MEDIAPIPE_HOLISTIC = "mediapipe_holistic"
    MEDIAPIPE_HANDS = "mediapipe_hands"
    MEDIAPIPE_POSE = "mediapipe_pose"
    MEDIAPIPE_FACE = "mediapipe_face"
    SYNTHETIC = "synthetic"


class ExecutionDevice(StrEnum):
    CPU = "cpu"
    GPU = "gpu"
    AUTO = "auto"


class ColorSpace(StrEnum):
    RGB = "rgb"
    BGR = "bgr"


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    WARNINGS = "warnings"


class ExportFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"
