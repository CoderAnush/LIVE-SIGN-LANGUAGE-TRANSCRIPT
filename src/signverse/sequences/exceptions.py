"""Sequence layer exceptions."""

from __future__ import annotations


class SequenceError(Exception):
    """Base sequence package error."""


class SequenceConfigError(SequenceError):
    """Invalid sequence configuration."""


class SequenceValidationError(SequenceError):
    """Sequence validation failed."""


class SequenceBuildError(SequenceError):
    """Failed to build temporal sequences from FrameFeatures."""


class SequenceExportError(SequenceError):
    """Failed to export sequences."""


class SequenceCacheError(SequenceError):
    """Cache misuse or capacity error."""


class SequenceBatchError(SequenceError):
    """Batching / padding batch error."""
