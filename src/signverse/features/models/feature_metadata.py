"""Feature metadata models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.features.constants import FEATURE_SCHEMA_VERSION
from signverse.features.types import NormalizationMethod
from signverse.features.utils import utc_now


class FeatureMetadata(BaseModel):
    schema_version: str = FEATURE_SCHEMA_VERSION
    frame_index: int | None = Field(default=None, ge=0)
    video_id: str | None = None
    dimension: int = Field(default=0, ge=0)
    normalization: NormalizationMethod = NormalizationMethod.NONE
    geometry_schema_version: str | None = None
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)
