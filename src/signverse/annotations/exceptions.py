"""Annotation-layer exceptions."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class AnnotationError(SignVerseError):
    """Base annotation error."""

    def __init__(self, message: str, *, code: str = "annotation_error") -> None:
        super().__init__(message, code=code)


class AnnotationAdapterError(AnnotationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="annotation_adapter_error")


class AnnotationNotFoundError(AnnotationError):
    def __init__(self, dataset_id: str) -> None:
        super().__init__(
            f"No annotation adapter for dataset: {dataset_id}",
            code="annotation_not_found",
        )
        self.dataset_id = dataset_id


class AnnotationParseError(AnnotationError):
    def __init__(self, message: str, *, path: str | None = None) -> None:
        super().__init__(message, code="annotation_parse_error")
        self.path = path


class AnnotationValidationError(AnnotationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="annotation_validation_error")


class AnnotationExportError(AnnotationError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="annotation_export_error")
