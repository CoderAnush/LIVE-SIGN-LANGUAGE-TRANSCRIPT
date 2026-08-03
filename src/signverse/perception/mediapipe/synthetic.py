"""Synthetic perception engine for hermetic tests (no MediaPipe)."""

from __future__ import annotations

from typing import Any

from signverse.perception.config import PerceptionConfig
from signverse.perception.constants import (
    FACE_LANDMARK_COUNT,
    HAND_LANDMARK_COUNT,
    POSE_LANDMARK_COUNT,
)
from signverse.perception.models.face import FaceLandmarks
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.hand import HandLandmarks
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import Landmark, LandmarkList, LandmarkMetadata
from signverse.perception.models.pose import PoseLandmarks
from signverse.perception.types import HandSide, PerceptionBackendKind


def _make_landmarks(count: int, *, seed: float = 0.1) -> LandmarkList:
    points = [
        Landmark(
            index=i,
            x=min(0.99, seed + (i % 10) * 0.01),
            y=min(0.99, seed + (i % 7) * 0.01),
            z=0.0,
            visibility=0.9,
            presence=0.95,
        )
        for i in range(count)
    ]
    return LandmarkList(landmarks=points, expected_count=count)


class SyntheticHolisticEngine:
    """Deterministic landmark generator for unit tests and offline demos."""

    kind = PerceptionBackendKind.SYNTHETIC

    def __init__(
        self,
        config: PerceptionConfig | None = None,
        *,
        include_pose: bool = True,
        include_face: bool = True,
        include_left_hand: bool = True,
        include_right_hand: bool = True,
    ) -> None:
        self.config = config or PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC)
        self.include_pose = include_pose
        self.include_face = include_face
        self.include_left_hand = include_left_hand
        self.include_right_hand = include_right_hand

    def open(self) -> None:
        return None

    def close(self) -> None:
        return None

    def __enter__(self) -> SyntheticHolisticEngine:
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def process_rgb(self, image: Any, *, frame: PerceptionFrame) -> HolisticLandmarks:
        del image  # structural only; ignores pixels intentionally
        pose = PoseLandmarks(
            landmarks=_make_landmarks(POSE_LANDMARK_COUNT, seed=0.1)
            if self.include_pose
            else LandmarkList(),
            detected=self.include_pose,
        )
        face = FaceLandmarks(
            landmarks=_make_landmarks(FACE_LANDMARK_COUNT, seed=0.2)
            if self.include_face
            else LandmarkList(),
            detected=self.include_face,
        )
        left = HandLandmarks(
            side=HandSide.LEFT,
            landmarks=_make_landmarks(HAND_LANDMARK_COUNT, seed=0.3)
            if self.include_left_hand
            else LandmarkList(),
            detected=self.include_left_hand,
            confidence=0.99 if self.include_left_hand else None,
        )
        right = HandLandmarks(
            side=HandSide.RIGHT,
            landmarks=_make_landmarks(HAND_LANDMARK_COUNT, seed=0.4)
            if self.include_right_hand
            else LandmarkList(),
            detected=self.include_right_hand,
            confidence=0.98 if self.include_right_hand else None,
        )
        metadata = LandmarkMetadata(
            backend=self.kind.value,
            model_complexity=self.config.model_complexity,
            frame_index=frame.frame_index,
            video_id=frame.video_id,
            timestamp_sec=frame.timestamp_sec,
            width=frame.width,
            height=frame.height,
        )
        return HolisticLandmarks(
            pose=pose,
            face=face,
            left_hand=left,
            right_hand=right,
            metadata=metadata,
        )
