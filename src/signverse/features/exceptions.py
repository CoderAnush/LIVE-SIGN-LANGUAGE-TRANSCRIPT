"""Feature-layer exceptions."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class FeatureError(SignVerseError):
    def __init__(self, message: str, *, code: str = "feature_error") -> None:
        super().__init__(message, code=code)


class FeatureConfigError(FeatureError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="feature_config_error")


class FeatureExtractionError(FeatureError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="feature_extraction_error")


class FeatureValidationError(FeatureError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="feature_validation_error")


class FeatureExportError(FeatureError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="feature_export_error")


class FeatureCacheError(FeatureError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="feature_cache_error")
