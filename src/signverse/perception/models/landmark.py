"""Canonical landmark primitives (no feature engineering)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from signverse.perception.constants import PERCEPTION_SCHEMA_VERSION
from signverse.perception.utils import utc_now


class Landmark(BaseModel):
    """Single 3D landmark in normalized image coordinates unless noted."""

    index: int = Field(ge=0)
    x: float
    y: float
    z: float = 0.0
    visibility: float | None = Field(default=None, ge=0.0, le=1.0)
    presence: float | None = Field(default=None, ge=0.0, le=1.0)
    attributes: dict[str, Any] = Field(default_factory=dict)


class LandmarkList(BaseModel):
    landmarks: list[Landmark] = Field(default_factory=list)
    expected_count: int | None = Field(default=None, ge=0)

    def __len__(self) -> int:
        return len(self.landmarks)

    def by_index(self, index: int) -> Landmark | None:
        for item in self.landmarks:
            if item.index == index:
                return item
        return None

    @model_validator(mode="after")
    def _unique_indices(self) -> LandmarkList:
        seen: set[int] = set()
        for lm in self.landmarks:
            if lm.index in seen:
                continue
            seen.add(lm.index)
        return self


class LandmarkMetadata(BaseModel):
    schema_version: str = PERCEPTION_SCHEMA_VERSION
    backend: str
    model_complexity: int | None = None
    frame_index: int | None = Field(default=None, ge=0)
    video_id: str | None = None
    timestamp_sec: float | None = Field(default=None, ge=0)
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    extracted_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @field_validator("backend")
    @classmethod
    def _backend_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("backend must be non-empty")
        return cleaned
