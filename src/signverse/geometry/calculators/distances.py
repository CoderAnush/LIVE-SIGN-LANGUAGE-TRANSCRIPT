"""Distance calculators."""

from __future__ import annotations

from signverse.geometry.utils import Vec3, distance


def joint_distance(a: Vec3 | None, b: Vec3 | None) -> float | None:
    if a is None or b is None:
        return None
    return distance(a, b)
