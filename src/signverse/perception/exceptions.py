"""Perception-layer exceptions."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class PerceptionError(SignVerseError):
    def __init__(self, message: str, *, code: str = "perception_error") -> None:
        super().__init__(message, code=code)


class PerceptionConfigError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_config_error")


class PerceptionBackendError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_backend_error")


class PerceptionExtractionError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_extraction_error")


class PerceptionNotFoundError(PerceptionError):
    def __init__(self, name: str) -> None:
        super().__init__(
            f"Perception extractor not registered: {name}",
            code="perception_not_found",
        )
        self.name = name


class PerceptionValidationError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_validation_error")


class PerceptionExportError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_export_error")


class PerceptionCacheError(PerceptionError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="perception_cache_error")
