"""Canonical holistic landmark bundle."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.models.face import FaceLandmarks
from signverse.perception.models.hand import HandLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.models.pose import PoseLandmarks
from signverse.perception.types import HandSide


class HolisticLandmarks(BaseModel):
    """Dataset/backend-independent multichannel landmarks for one frame."""

    pose: PoseLandmarks = Field(default_factory=PoseLandmarks)
    face: FaceLandmarks = Field(default_factory=FaceLandmarks)
    left_hand: HandLandmarks = Field(
        default_factory=lambda: HandLandmarks(side=HandSide.LEFT)
    )
    right_hand: HandLandmarks = Field(
        default_factory=lambda: HandLandmarks(side=HandSide.RIGHT)
    )
    metadata: LandmarkMetadata | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)

    @property
    def any_hand_detected(self) -> bool:
        return self.left_hand.detected or self.right_hand.detected

    @property
    def pose_detected(self) -> bool:
        return self.pose.detected
