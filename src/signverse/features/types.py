"""Feature engineering enumerations."""

from __future__ import annotations

from enum import StrEnum


class FeatureDtype(StrEnum):
    FLOAT = "float"
    INT = "int"
    BOOL = "bool"
    CATEGORICAL = "categorical"


class NormalizationMethod(StrEnum):
    NONE = "none"
    MINMAX = "minmax"
    ZSCORE = "zscore"
    SCALE = "scale"
    LENGTH = "length"


class ExportFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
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


class FeatureGroup(StrEnum):
    HAND = "hand"
    POSE = "pose"
    FACE = "face"
    BODY = "body"
    ORIENTATION = "orientation"
    SYMMETRY = "symmetry"
    RELATIVE = "relative"
    CONFIDENCE = "confidence"
    VISIBILITY = "visibility"
    DISTANCE = "distance"
    ANGLE = "angle"
