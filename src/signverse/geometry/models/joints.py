"""Joint and bone geometry primitives."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.types import BodySide, BoneName, JointName


class RelativeCoordinate(BaseModel):
    """Point relative to a local skeletal frame (after optional normalization)."""

    x: float
    y: float
    z: float = 0.0
    frame: str = "local"
    attributes: dict[str, Any] = Field(default_factory=dict)


class JointAngle(BaseModel):
    name: JointName | str
    radians: float | None = None
    degrees: float | None = None
    side: BodySide | str | None = None
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    attributes: dict[str, Any] = Field(default_factory=dict)


class BoneVector(BaseModel):
    name: BoneName | str
    dx: float
    dy: float
    dz: float = 0.0
    length: float | None = None
    side: BodySide | str | None = None
    unit_x: float | None = None
    unit_y: float | None = None
    unit_z: float | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class BoneLength(BaseModel):
    name: BoneName | str
    length: float
    side: BodySide | str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
