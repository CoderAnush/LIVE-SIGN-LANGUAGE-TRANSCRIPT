"""Orientation calculators (palm, hand, body, head)."""

from __future__ import annotations

from signverse.geometry.models.orientation import (
    BodyOrientation,
    HandOrientation,
    HeadOrientation,
    PalmOrientation,
)
from signverse.geometry.types import HandSide
from signverse.geometry.utils import (
    Vec3,
    cross,
    midpoint,
    normalize,
    sub,
    yaw_pitch_roll_from_axes,
)


def palm_orientation(
    wrist: Vec3 | None,
    index_mcp: Vec3 | None,
    pinky_mcp: Vec3 | None,
    *,
    side: HandSide,
) -> PalmOrientation | None:
    if wrist is None or index_mcp is None or pinky_mcp is None:
        return None
    v1 = sub(index_mcp, wrist)
    v2 = sub(pinky_mcp, wrist)
    normal = normalize(cross(v1, v2))
    if normal is None:
        return None
    yaw, pitch, roll = yaw_pitch_roll_from_axes(normal)
    return PalmOrientation(
        side=side,
        yaw=yaw,
        pitch=pitch,
        roll=roll,
        normal_x=normal.x,
        normal_y=normal.y,
        normal_z=normal.z,
    )


def hand_orientation_from_palm(
    palm: PalmOrientation | None,
    *,
    side: HandSide,
    forward: Vec3 | None = None,
) -> HandOrientation | None:
    if palm is None and forward is None:
        return None
    if forward is not None:
        yaw, pitch, roll = yaw_pitch_roll_from_axes(forward)
        return HandOrientation(
            side=side,
            yaw=yaw,
            pitch=pitch,
            roll=roll,
            palm=palm,
            normal_x=palm.normal_x if palm else None,
            normal_y=palm.normal_y if palm else None,
            normal_z=palm.normal_z if palm else None,
        )
    assert palm is not None
    return HandOrientation(
        side=side,
        yaw=palm.yaw,
        pitch=palm.pitch,
        roll=palm.roll,
        palm=palm,
        normal_x=palm.normal_x,
        normal_y=palm.normal_y,
        normal_z=palm.normal_z,
    )


def body_orientation(
    left_shoulder: Vec3 | None,
    right_shoulder: Vec3 | None,
    left_hip: Vec3 | None = None,
    right_hip: Vec3 | None = None,
) -> BodyOrientation | None:
    if left_shoulder is None or right_shoulder is None:
        return None
    shoulder_vec = sub(right_shoulder, left_shoulder)
    up: Vec3 | None = None
    if left_hip is not None and right_hip is not None:
        mid_shoulder = midpoint(left_shoulder, right_shoulder)
        mid_hip = midpoint(left_hip, right_hip)
        up = sub(mid_shoulder, mid_hip)
    # Approximate torso facing from cross of shoulder and up/world.
    normal = None
    if up is not None:
        normal = normalize(cross(shoulder_vec, up))
    else:
        normal = normalize(cross(shoulder_vec, Vec3(0.0, 1.0, 0.0)))
    yaw, pitch, roll = yaw_pitch_roll_from_axes(normal, up)
    return BodyOrientation(
        yaw=yaw,
        pitch=pitch,
        roll=roll,
        normal_x=normal.x if normal else None,
        normal_y=normal.y if normal else None,
        normal_z=normal.z if normal else None,
    )


def head_orientation(
    nose: Vec3 | None,
    left_eye: Vec3 | None,
    right_eye: Vec3 | None,
) -> HeadOrientation | None:
    if nose is None or left_eye is None or right_eye is None:
        return None
    eye_line = sub(right_eye, left_eye)
    mid_eyes = midpoint(left_eye, right_eye)
    forward = normalize(sub(nose, mid_eyes))
    if forward is None:
        return None
    up_guess = cross(eye_line, forward)
    yaw, pitch, roll = yaw_pitch_roll_from_axes(forward, up_guess)
    return HeadOrientation(
        yaw=yaw,
        pitch=pitch,
        roll=roll,
        normal_x=forward.x,
        normal_y=forward.y,
        normal_z=forward.z,
    )
