"""Annotation abstraction layer (Phase 2) — dataset-independent models only."""

from __future__ import annotations

from signverse.annotations.exporter import AnnotationExporter, ExportFormat
from signverse.annotations.models import (
    DatasetMetadata,
    FrameAnnotation,
    GlossAnnotation,
    SentenceAnnotation,
    SignerMetadata,
    SplitMetadata,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.registry import AnnotationRegistry
from signverse.annotations.schema import ANNOTATION_SCHEMA_VERSION
from signverse.annotations.validator import AnnotationValidator

__all__ = [
    "ANNOTATION_SCHEMA_VERSION",
    "AnnotationExporter",
    "AnnotationRegistry",
    "AnnotationValidator",
    "DatasetMetadata",
    "ExportFormat",
    "FrameAnnotation",
    "GlossAnnotation",
    "SentenceAnnotation",
    "SignerMetadata",
    "SplitMetadata",
    "VideoAnnotation",
    "VideoMetadata",
]
