"""Model package exceptions."""

from __future__ import annotations


class ModelError(Exception):
    """Base model package error."""


class ModelConfigError(ModelError):
    """Invalid training / model configuration."""


class ModelDependencyError(ModelError):
    """Required optional dependency (e.g. torch) is missing."""


class ModelTrainError(ModelError):
    """Training failed."""


class ModelCheckpointError(ModelError):
    """Checkpoint save/load failed."""


class ModelExportError(ModelError):
    """Model export failed."""


class ModelEvaluationError(ModelError):
    """Evaluation failed."""
