"""Temporal sequence enumerations."""

from __future__ import annotations

from enum import StrEnum


class WindowMode(StrEnum):
    """How frames are cut into sequences."""

    FIXED = "fixed"
    VARIABLE = "variable"
    SLIDING = "sliding"


class PadMode(StrEnum):
    """Where padding is applied."""

    RIGHT = "right"
    LEFT = "left"


class PadValueMode(StrEnum):
    """How padded timesteps are filled."""

    ZERO = "zero"
    CONSTANT = "constant"
    MASK = "mask"


class SampleStrategy(StrEnum):
    SEQUENTIAL = "sequential"
    RANDOM = "random"
    BALANCED = "balanced"
    DETERMINISTIC = "deterministic"


class ExportFormat(StrEnum):
    JSON = "json"
    NUMPY = "numpy"
    PARQUET = "parquet"


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    WARNINGS = "warnings"


class MaskKind(StrEnum):
    PADDING = "padding"
    SEQUENCE = "sequence"
    ATTENTION = "attention"
