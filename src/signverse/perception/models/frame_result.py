"""Per-frame perception result models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.types import ColorSpace


class PerceptionFrame(BaseModel):
    """Canonical frame identity for extraction (pixels travel out-of-band)."""

    frame_index: int = Field(ge=0)
    video_id: str | None = None
    timestamp_sec: float | None = Field(default=None, ge=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    color_space: ColorSpace = ColorSpace.RGB
    attributes: dict[str, Any] = Field(default_factory=dict)


class FrameLandmarks(BaseModel):
    frame: PerceptionFrame
    landmarks: HolisticLandmarks
    metadata: LandmarkMetadata | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
