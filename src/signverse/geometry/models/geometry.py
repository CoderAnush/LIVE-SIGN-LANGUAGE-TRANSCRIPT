"""Top-level skeleton geometry result."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.constants import GEOMETRY_SCHEMA_VERSION
from signverse.geometry.models.hands import HandGeometry
from signverse.geometry.models.pose import FaceGeometry, PoseGeometry
from signverse.geometry.models.statistics import GeometryStatistics
from signverse.geometry.types import HandSide
from signverse.geometry.utils import utc_now


class SkeletonGeometry(BaseModel):
    """Canonical geometric representation derived from HolisticLandmarks."""

    schema_version: str = GEOMETRY_SCHEMA_VERSION
    frame_index: int | None = Field(default=None, ge=0)
    video_id: str | None = None
    left_hand: HandGeometry = Field(
        default_factory=lambda: HandGeometry(side=HandSide.LEFT)
    )
    right_hand: HandGeometry = Field(
        default_factory=lambda: HandGeometry(side=HandSide.RIGHT)
    )
    pose: PoseGeometry = Field(default_factory=PoseGeometry)
    face: FaceGeometry = Field(default_factory=FaceGeometry)
    symmetry_score: float | None = Field(default=None, ge=0.0, le=1.0)
    statistics: GeometryStatistics = Field(default_factory=GeometryStatistics)
    normalized: bool = False
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)
