"""Left/right symmetry scores (static)."""

from __future__ import annotations

from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.joints import JointAngle


def _angle_map(angles: list[JointAngle]) -> dict[str, float]:
    out: dict[str, float] = {}
    for angle in angles:
        key = str(angle.name).replace("left_", "").replace("right_", "")
        value = angle.degrees if angle.degrees is not None else (
            (angle.radians * 57.2957795) if angle.radians is not None else None
        )
        if value is not None:
            out[key] = value
    return out


def pair_symmetry(left: dict[str, float], right: dict[str, float]) -> float | None:
    keys = set(left) & set(right)
    if not keys:
        return None
    total = 0.0
    for key in keys:
        diff = abs(left[key] - right[key])
        # Map angular difference to [0,1] similarity with 180° worst case.
        total += max(0.0, 1.0 - diff / 180.0)
    return total / len(keys)


def compute_symmetry(skeleton: SkeletonGeometry) -> float | None:
    scores: list[float] = []
    if skeleton.left_hand.detected and skeleton.right_hand.detected:
        s = pair_symmetry(
            _angle_map(skeleton.left_hand.angles),
            _angle_map(skeleton.right_hand.angles),
        )
        if s is not None:
            scores.append(s)
    if skeleton.pose.detected:
        left_pose = {
            k: v
            for k, v in _angle_map(skeleton.pose.angles).items()
            if "left" in str(k) or k in {"elbow", "shoulder", "hip"}
        }
        # remap using full names
        left_map: dict[str, float] = {}
        right_map: dict[str, float] = {}
        for angle in skeleton.pose.angles:
            name = str(angle.name)
            val = angle.degrees if angle.degrees is not None else None
            if val is None:
                continue
            if name.startswith("left_"):
                left_map[name.removeprefix("left_")] = val
            elif name.startswith("right_"):
                right_map[name.removeprefix("right_")] = val
        s = pair_symmetry(left_map, right_map)
        if s is not None:
            scores.append(s)
        del left_pose
    if not scores:
        return None
    return sum(scores) / len(scores)
