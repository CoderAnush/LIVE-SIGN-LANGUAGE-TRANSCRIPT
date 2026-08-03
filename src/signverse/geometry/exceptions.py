"""Geometry exceptions."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class GeometryError(SignVerseError):
    def __init__(self, message: str, *, code: str = "geometry_error") -> None:
        super().__init__(message, code=code)


class GeometryConfigError(GeometryError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="geometry_config_error")


class GeometryComputationError(GeometryError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="geometry_computation_error")


class GeometryValidationError(GeometryError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="geometry_validation_error")


class GeometryExportError(GeometryError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="geometry_export_error")


class GeometryCacheError(GeometryError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="geometry_cache_error")
