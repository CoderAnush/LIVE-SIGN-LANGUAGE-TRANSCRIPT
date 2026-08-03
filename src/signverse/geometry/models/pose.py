"""Pose and face geometry models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.models.joints import BoneLength, BoneVector, JointAngle
from signverse.geometry.models.orientation import BodyOrientation, HeadOrientation


class PoseGeometry(BaseModel):
    detected: bool = False
    angles: list[JointAngle] = Field(default_factory=list)
    bones: list[BoneVector] = Field(default_factory=list)
    bone_lengths: list[BoneLength] = Field(default_factory=list)
    body_orientation: BodyOrientation | None = None
    shoulder_width: float | None = None
    hip_width: float | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class FaceGeometry(BaseModel):
    detected: bool = False
    head_orientation: HeadOrientation | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
