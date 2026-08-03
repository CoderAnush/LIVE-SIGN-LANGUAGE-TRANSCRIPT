"""Convert MediaPipe-like landmark iterable into canonical models."""

from __future__ import annotations

from typing import Any, Protocol

from signverse.perception.constants import (
    FACE_LANDMARK_COUNT,
    HAND_LANDMARK_COUNT,
    POSE_LANDMARK_COUNT,
)
from signverse.perception.models.face import FaceLandmarks
from signverse.perception.models.hand import HandLandmarks
from signverse.perception.models.landmark import Landmark, LandmarkList
from signverse.perception.models.pose import PoseLandmarks
from signverse.perception.types import HandSide
from signverse.perception.utils import clamp01, optional_float


class _HasXYZ(Protocol):
    x: float
    y: float
    z: float


def _landmark_from_mp(index: int, lm: Any) -> Landmark:
    visibility = optional_float(getattr(lm, "visibility", None))
    presence = optional_float(getattr(lm, "presence", None))
    return Landmark(
        index=index,
        x=float(lm.x),
        y=float(lm.y),
        z=float(getattr(lm, "z", 0.0) or 0.0),
        visibility=clamp01(visibility),
        presence=clamp01(presence),
    )


def convert_landmark_list(
    raw: Any | None,
    *,
    expected_count: int | None = None,
) -> LandmarkList:
    if raw is None:
        return LandmarkList(landmarks=[], expected_count=expected_count)
    iterable = getattr(raw, "landmark", raw)
    items: list[Landmark] = []
    for index, lm in enumerate(iterable):
        items.append(_landmark_from_mp(index, lm))
    return LandmarkList(landmarks=items, expected_count=expected_count)


def convert_pose_landmarks(raw: Any | None) -> PoseLandmarks:
    landmarks = convert_landmark_list(raw, expected_count=POSE_LANDMARK_COUNT)
    return PoseLandmarks(landmarks=landmarks, detected=len(landmarks) > 0)


def convert_face_landmarks(raw: Any | None) -> FaceLandmarks:
    landmarks = convert_landmark_list(raw, expected_count=FACE_LANDMARK_COUNT)
    return FaceLandmarks(landmarks=landmarks, detected=len(landmarks) > 0)


def convert_hand_landmarks(
    raw: Any | None,
    *,
    side: HandSide,
    confidence: float | None = None,
) -> HandLandmarks:
    landmarks = convert_landmark_list(raw, expected_count=HAND_LANDMARK_COUNT)
    return HandLandmarks(
        side=side,
        landmarks=landmarks,
        detected=len(landmarks) > 0,
        confidence=clamp01(confidence),
    )
