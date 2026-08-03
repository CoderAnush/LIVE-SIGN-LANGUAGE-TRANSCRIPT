"""Feature statistics models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class FeatureStatistics(BaseModel):
    dimension: int = 0
    non_zero_count: int = 0
    mean: float | None = None
    std: float | None = None
    min_value: float | None = None
    max_value: float | None = None
    nan_count: int = 0
    inf_count: int = 0
    attributes: dict[str, Any] = Field(default_factory=dict)
