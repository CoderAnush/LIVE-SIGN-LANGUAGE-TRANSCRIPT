"""Vector / bone vector calculators."""

from __future__ import annotations

from signverse.geometry.models.joints import BoneLength, BoneVector
from signverse.geometry.types import BodySide
from signverse.geometry.utils import Vec3, distance, normalize, sub


def bone_vector(
    name: str,
    start: Vec3 | None,
    end: Vec3 | None,
    *,
    side: BodySide | str | None = None,
) -> BoneVector | None:
    if start is None or end is None:
        return None
    v = sub(end, start)
    length = distance(start, end)
    unit = normalize(v)
    return BoneVector(
        name=name,
        dx=v.x,
        dy=v.y,
        dz=v.z,
        length=length,
        side=side,
        unit_x=unit.x if unit else None,
        unit_y=unit.y if unit else None,
        unit_z=unit.z if unit else None,
    )


def bone_length_from_vector(vector: BoneVector) -> BoneLength | None:
    if vector.length is None:
        return None
    return BoneLength(name=vector.name, length=vector.length, side=vector.side)
