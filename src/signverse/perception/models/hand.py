"""Canonical hand landmark models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.constants import HAND_LANDMARK_COUNT
from signverse.perception.models.landmark import LandmarkList
from signverse.perception.types import HandSide


class HandLandmarks(BaseModel):
    side: HandSide
    landmarks: LandmarkList = Field(default_factory=LandmarkList)
    detected: bool = False
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @property
    def expected_count(self) -> int:
        return HAND_LANDMARK_COUNT
