"""Hand geometry models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.models.joints import BoneLength, BoneVector, JointAngle, RelativeCoordinate
from signverse.geometry.models.orientation import HandOrientation, PalmOrientation
from signverse.geometry.types import FingerName, HandSide


class FingerState(BaseModel):
    finger: FingerName | str
    side: HandSide | str
    angles: list[JointAngle] = Field(default_factory=list)
    extended_estimate: bool | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class FingerSpread(BaseModel):
    side: HandSide | str
    index_middle: float | None = None
    middle_ring: float | None = None
    ring_pinky: float | None = None
    thumb_index: float | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class HandGeometry(BaseModel):
    side: HandSide | str
    detected: bool = False
    angles: list[JointAngle] = Field(default_factory=list)
    bones: list[BoneVector] = Field(default_factory=list)
    bone_lengths: list[BoneLength] = Field(default_factory=list)
    fingers: list[FingerState] = Field(default_factory=list)
    spread: FingerSpread | None = None
    palm_width: float | None = None
    hand_span: float | None = None
    thumb_index_distance: float | None = None
    orientation: HandOrientation | None = None
    palm_orientation: PalmOrientation | None = None
    relative_points: list[RelativeCoordinate] = Field(default_factory=list)
    mirrored_to_canonical: bool = False
    attributes: dict[str, Any] = Field(default_factory=dict)
