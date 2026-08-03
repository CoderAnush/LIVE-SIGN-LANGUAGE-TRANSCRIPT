"""Feature schema descriptors."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.features.constants import FEATURE_SCHEMA_VERSION
from signverse.features.types import FeatureDtype, FeatureGroup


class FeatureSpec(BaseModel):
    name: str
    description: str = ""
    units: str | None = None
    range_min: float | None = None
    range_max: float | None = None
    dtype: FeatureDtype = FeatureDtype.FLOAT
    group: FeatureGroup | str = FeatureGroup.BODY
    source_geometry: str = ""
    attributes: dict[str, Any] = Field(default_factory=dict)


class FeatureSchema(BaseModel):
    schema_version: str = FEATURE_SCHEMA_VERSION
    features: list[FeatureSpec] = Field(default_factory=list)

    def names(self) -> list[str]:
        return [f.name for f in self.features]

    def by_name(self, name: str) -> FeatureSpec | None:
        for spec in self.features:
            if spec.name == name:
                return spec
        return None

    def dimension(self) -> int:
        return len(self.features)
