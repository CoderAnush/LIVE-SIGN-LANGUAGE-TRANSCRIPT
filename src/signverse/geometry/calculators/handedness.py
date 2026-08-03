"""Handedness normalization helpers (mirror left → canonical right frame)."""

from __future__ import annotations

from signverse.geometry.models.hands import HandGeometry
from signverse.geometry.models.joints import BoneVector, JointAngle, RelativeCoordinate
from signverse.geometry.types import HandSide


def mirror_x(value: float) -> float:
    return -value


def normalize_hand_geometry(
    hand: HandGeometry,
    *,
    mirror_left: bool,
) -> HandGeometry:
    """Return a geometric view optionally mirrored so left matches right-handed layout.

    Does not invent points; only flips x-components of derived geometry when requested.
    """
    if not mirror_left or hand.side != HandSide.LEFT or not hand.detected:
        return hand

    angles = [
        JointAngle(
            name=a.name,
            radians=a.radians,
            degrees=a.degrees,
            side=a.side,
            confidence=a.confidence,
            attributes={**a.attributes, "mirrored": True},
        )
        for a in hand.angles
    ]
    bones = [
        BoneVector(
            name=b.name,
            dx=mirror_x(b.dx),
            dy=b.dy,
            dz=b.dz,
            length=b.length,
            side=b.side,
            unit_x=mirror_x(b.unit_x) if b.unit_x is not None else None,
            unit_y=b.unit_y,
            unit_z=b.unit_z,
            attributes={**b.attributes, "mirrored": True},
        )
        for b in hand.bones
    ]
    relatives = [
        RelativeCoordinate(
            x=mirror_x(p.x),
            y=p.y,
            z=p.z,
            frame=p.frame,
            attributes={**p.attributes, "mirrored": True},
        )
        for p in hand.relative_points
    ]
    palm = hand.palm_orientation
    if palm is not None:
        palm = palm.model_copy(
            update={
                "normal_x": mirror_x(palm.normal_x) if palm.normal_x is not None else None,
                "yaw": mirror_x(palm.yaw) if palm.yaw is not None else None,
                "attributes": {**palm.attributes, "mirrored": True},
            }
        )
    orientation = hand.orientation
    if orientation is not None:
        orientation = orientation.model_copy(
            update={
                "normal_x": mirror_x(orientation.normal_x)
                if orientation.normal_x is not None
                else None,
                "yaw": mirror_x(orientation.yaw) if orientation.yaw is not None else None,
                "palm": palm,
                "attributes": {**orientation.attributes, "mirrored": True},
            }
        )
    return hand.model_copy(
        update={
            "angles": angles,
            "bones": bones,
            "relative_points": relatives,
            "palm_orientation": palm,
            "orientation": orientation,
            "mirrored_to_canonical": True,
            "attributes": {**hand.attributes, "canonical_hand": "right_mirrored_left"},
        }
    )
