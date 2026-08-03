"""Canonical face landmark models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.constants import FACE_LANDMARK_COUNT
from signverse.perception.models.landmark import LandmarkList


class FaceLandmarks(BaseModel):
    landmarks: LandmarkList = Field(default_factory=LandmarkList)
    detected: bool = False
    attributes: dict[str, Any] = Field(default_factory=dict)

    @property
    def expected_count(self) -> int:
        return FACE_LANDMARK_COUNT
