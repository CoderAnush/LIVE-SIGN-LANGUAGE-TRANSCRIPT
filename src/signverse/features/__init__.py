"""Feature engineering layer (Phase 6) — static FrameFeatures only."""

from __future__ import annotations

from signverse.features.cache import FeatureCache
from signverse.features.config import FeatureConfig
from signverse.features.constants import FEATURE_SCHEMA_VERSION
from signverse.features.exporter import FeatureExporter
from signverse.features.feature_engine import FeatureEngine
from signverse.features.feature_pipeline import FeaturePipeline
from signverse.features.models import (
    FeatureMetadata,
    FeatureSchema,
    FeatureSpec,
    FeatureStatistics,
    FeatureVector,
    FrameFeatures,
)
from signverse.features.registry import FeatureRegistry
from signverse.features.validator import FeatureValidationReport, FeatureValidator

__all__ = [
    "FEATURE_SCHEMA_VERSION",
    "FeatureCache",
    "FeatureConfig",
    "FeatureEngine",
    "FeatureExporter",
    "FeatureMetadata",
    "FeaturePipeline",
    "FeatureRegistry",
    "FeatureSchema",
    "FeatureSpec",
    "FeatureStatistics",
    "FeatureValidationReport",
    "FeatureValidator",
    "FeatureVector",
    "FrameFeatures",
]
