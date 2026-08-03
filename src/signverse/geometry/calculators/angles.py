"""Angle calculators for hands and pose (static geometry)."""

from __future__ import annotations

from signverse.geometry.models.joints import JointAngle
from signverse.geometry.types import BodySide, JointName
from signverse.geometry.utils import Vec3, joint_angle, radians_to_degrees


def make_joint_angle(
    name: JointName | str,
    a: Vec3 | None,
    b: Vec3 | None,
    c: Vec3 | None,
    *,
    side: BodySide | str | None = None,
    in_degrees: bool = True,
) -> JointAngle | None:
    if a is None or b is None or c is None:
        return None
    rad = joint_angle(a, b, c)
    if rad is None:
        return None
    return JointAngle(
        name=name,
        radians=rad,
        degrees=radians_to_degrees(rad) if in_degrees else None,
        side=side,
    )


def hand_joint_specs() -> list[tuple[JointName, int, int, int]]:
    """(name, proximal, joint, distal) MediaPipe hand indices."""
    return [
        (JointName.THUMB_CMC, 0, 1, 2),
        (JointName.THUMB_MCP, 1, 2, 3),
        (JointName.THUMB_IP, 2, 3, 4),
        (JointName.INDEX_MCP, 0, 5, 6),
        (JointName.INDEX_PIP, 5, 6, 7),
        (JointName.INDEX_DIP, 6, 7, 8),
        (JointName.MIDDLE_MCP, 0, 9, 10),
        (JointName.MIDDLE_PIP, 9, 10, 11),
        (JointName.MIDDLE_DIP, 10, 11, 12),
        (JointName.RING_MCP, 0, 13, 14),
        (JointName.RING_PIP, 13, 14, 15),
        (JointName.RING_DIP, 14, 15, 16),
        (JointName.PINKY_MCP, 0, 17, 18),
        (JointName.PINKY_PIP, 17, 18, 19),
        (JointName.PINKY_DIP, 18, 19, 20),
    ]


def pose_joint_specs() -> list[tuple[JointName, int, int, int, BodySide | None]]:
    from signverse.geometry.constants import (
        POSE_LEFT_ELBOW,
        POSE_LEFT_HIP,
        POSE_LEFT_SHOULDER,
        POSE_LEFT_WRIST,
        POSE_NOSE,
        POSE_RIGHT_ELBOW,
        POSE_RIGHT_HIP,
        POSE_RIGHT_SHOULDER,
        POSE_RIGHT_WRIST,
    )

    return [
        (
            JointName.LEFT_ELBOW,
            POSE_LEFT_SHOULDER,
            POSE_LEFT_ELBOW,
            POSE_LEFT_WRIST,
            BodySide.LEFT,
        ),
        (
            JointName.RIGHT_ELBOW,
            POSE_RIGHT_SHOULDER,
            POSE_RIGHT_ELBOW,
            POSE_RIGHT_WRIST,
            BodySide.RIGHT,
        ),
        (
            JointName.LEFT_SHOULDER,
            POSE_LEFT_ELBOW,
            POSE_LEFT_SHOULDER,
            POSE_RIGHT_SHOULDER,
            BodySide.LEFT,
        ),
        (
            JointName.RIGHT_SHOULDER,
            POSE_RIGHT_ELBOW,
            POSE_RIGHT_SHOULDER,
            POSE_LEFT_SHOULDER,
            BodySide.RIGHT,
        ),
        (
            JointName.LEFT_HIP,
            POSE_LEFT_SHOULDER,
            POSE_LEFT_HIP,
            POSE_RIGHT_HIP,
            BodySide.LEFT,
        ),
        (
            JointName.RIGHT_HIP,
            POSE_RIGHT_SHOULDER,
            POSE_RIGHT_HIP,
            POSE_LEFT_HIP,
            BodySide.RIGHT,
        ),
        (
            JointName.NECK,
            POSE_LEFT_SHOULDER,
            POSE_NOSE,
            POSE_RIGHT_SHOULDER,
            BodySide.CENTER,
        ),
    ]
