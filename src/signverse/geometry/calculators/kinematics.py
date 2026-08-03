"""Static kinematic relationships only — no temporal velocity/acceleration."""

from __future__ import annotations

from signverse.geometry.models.joints import RelativeCoordinate
from signverse.geometry.utils import Vec3, sub


def relative_to_origin(point: Vec3, origin: Vec3) -> RelativeCoordinate:
    """Express a point relative to an origin (translation relationship only)."""
    delta = sub(point, origin)
    return RelativeCoordinate(x=delta.x, y=delta.y, z=delta.z, frame="origin_relative")
