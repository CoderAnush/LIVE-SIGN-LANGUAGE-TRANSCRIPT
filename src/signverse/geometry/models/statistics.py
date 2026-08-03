"""Geometry statistics model."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class GeometryStatistics(BaseModel):
    joint_angle_count: int = 0
    bone_vector_count: int = 0
    bone_length_count: int = 0
    left_hand_detected: bool = False
    right_hand_detected: bool = False
    pose_detected: bool = False
    face_detected: bool = False
    landmark_visibility_mean: float | None = None
    landmark_visibility_min: float | None = None
    completeness_ratio: float | None = Field(default=None, ge=0.0, le=1.0)
    attributes: dict[str, Any] = Field(default_factory=dict)
