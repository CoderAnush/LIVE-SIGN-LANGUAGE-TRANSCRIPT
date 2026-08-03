"""Dataset-domain errors."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class DatasetError(SignVerseError):
    """Base error for dataset management."""

    def __init__(self, message: str, *, code: str = "dataset_error") -> None:
        super().__init__(message, code=code)


class DatasetNotFoundError(DatasetError):
    """Dataset id or configuration is unknown."""

    def __init__(self, dataset_id: str) -> None:
        super().__init__(f"Unknown dataset: {dataset_id}", code="dataset_not_found")
        self.dataset_id = dataset_id


class DatasetConfigError(DatasetError):
    """Dataset YAML configuration is invalid."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="dataset_config_error")


class DatasetValidationFailedError(DatasetError):
    """Validation completed with fatal structural issues."""

    def __init__(self, dataset_id: str, message: str) -> None:
        super().__init__(
            f"Validation failed for {dataset_id}: {message}",
            code="dataset_validation_failed",
        )
        self.dataset_id = dataset_id
