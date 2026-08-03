"""Multi-frame extraction result models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.constants import PERCEPTION_SCHEMA_VERSION
from signverse.perception.models.frame_result import FrameLandmarks
from signverse.perception.utils import utc_now


class ExtractionStatistics(BaseModel):
    frame_count: int = 0
    frames_with_pose: int = 0
    frames_with_face: int = 0
    frames_with_left_hand: int = 0
    frames_with_right_hand: int = 0
    frames_missing_both_hands: int = 0
    duration_sec: float | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class ExtractionResult(BaseModel):
    video_id: str | None = None
    schema_version: str = PERCEPTION_SCHEMA_VERSION
    backend: str
    frames: list[FrameLandmarks] = Field(default_factory=list)
    statistics: ExtractionStatistics = Field(default_factory=ExtractionStatistics)
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)

    def recompute_statistics(self) -> ExtractionStatistics:
        stats = ExtractionStatistics(frame_count=len(self.frames))
        for item in self.frames:
            lm = item.landmarks
            if lm.pose.detected:
                stats.frames_with_pose += 1
            if lm.face.detected:
                stats.frames_with_face += 1
            if lm.left_hand.detected:
                stats.frames_with_left_hand += 1
            if lm.right_hand.detected:
                stats.frames_with_right_hand += 1
            if not lm.any_hand_detected:
                stats.frames_missing_both_hands += 1
        self.statistics = stats
        return stats
