"""Orientation models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.types import BodySide, HandSide


class Orientation3D(BaseModel):
    yaw: float | None = None
    pitch: float | None = None
    roll: float | None = None
    normal_x: float | None = None
    normal_y: float | None = None
    normal_z: float | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class PalmOrientation(Orientation3D):
    side: HandSide | str


class HandOrientation(Orientation3D):
    side: HandSide | str
    palm: PalmOrientation | None = None


class BodyOrientation(Orientation3D):
    shoulder_side: BodySide | str | None = None


class HeadOrientation(Orientation3D):
    pass
