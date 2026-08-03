"""Shared extractor helpers."""

from __future__ import annotations

from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureDtype, FeatureGroup
from signverse.features.utils import safe_float


def spec(
    name: str,
    *,
    description: str,
    group: FeatureGroup,
    source: str,
    units: str | None = None,
    dtype: FeatureDtype = FeatureDtype.FLOAT,
    lo: float | None = None,
    hi: float | None = None,
) -> FeatureSpec:
    return FeatureSpec(
        name=name,
        description=description,
        units=units,
        range_min=lo,
        range_max=hi,
        dtype=dtype,
        group=group,
        source_geometry=source,
    )


def pair(name: str, value: float | int | bool | None, fill: float = 0.0) -> tuple[str, float]:
    return name, safe_float(value, default=fill)
