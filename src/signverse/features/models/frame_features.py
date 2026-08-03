"""Frame-level feature payload."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.features.constants import FEATURE_SCHEMA_VERSION
from signverse.features.models.feature_metadata import FeatureMetadata
from signverse.features.models.feature_schema import FeatureSchema
from signverse.features.models.feature_statistics import FeatureStatistics
from signverse.features.models.feature_vector import FeatureVector
from signverse.features.utils import utc_now


class FrameFeatures(BaseModel):
    """Canonical per-frame feature output for later ML phases."""

    schema_version: str = FEATURE_SCHEMA_VERSION
    vector: FeatureVector = Field(default_factory=FeatureVector)
    feature_schema: FeatureSchema = Field(default_factory=FeatureSchema)
    metadata: FeatureMetadata = Field(default_factory=FeatureMetadata)
    statistics: FeatureStatistics = Field(default_factory=FeatureStatistics)
    groups: dict[str, list[str]] = Field(default_factory=dict)
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)
