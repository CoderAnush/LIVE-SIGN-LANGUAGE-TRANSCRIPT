"""Aggregate geometry statistics."""

from __future__ import annotations

from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.statistics import GeometryStatistics
from signverse.perception.models.holistic import HolisticLandmarks


def visibility_stats(landmarks: HolisticLandmarks) -> tuple[float | None, float | None]:
    values: list[float] = []
    for channel in (
        landmarks.pose.landmarks.landmarks,
        landmarks.face.landmarks.landmarks,
        landmarks.left_hand.landmarks.landmarks,
        landmarks.right_hand.landmarks.landmarks,
    ):
        for lm in channel:
            if lm.visibility is not None:
                values.append(lm.visibility)
    if not values:
        return None, None
    return sum(values) / len(values), min(values)


def compute_statistics(
    skeleton: SkeletonGeometry,
    *,
    source: HolisticLandmarks | None = None,
) -> GeometryStatistics:
    angle_count = (
        len(skeleton.left_hand.angles)
        + len(skeleton.right_hand.angles)
        + len(skeleton.pose.angles)
    )
    bone_count = (
        len(skeleton.left_hand.bones)
        + len(skeleton.right_hand.bones)
        + len(skeleton.pose.bones)
    )
    length_count = (
        len(skeleton.left_hand.bone_lengths)
        + len(skeleton.right_hand.bone_lengths)
        + len(skeleton.pose.bone_lengths)
    )
    present = 0
    possible = 4
    if skeleton.left_hand.detected:
        present += 1
    if skeleton.right_hand.detected:
        present += 1
    if skeleton.pose.detected:
        present += 1
    if skeleton.face.detected:
        present += 1
    v_mean, v_min = (None, None)
    if source is not None:
        v_mean, v_min = visibility_stats(source)
    return GeometryStatistics(
        joint_angle_count=angle_count,
        bone_vector_count=bone_count,
        bone_length_count=length_count,
        left_hand_detected=skeleton.left_hand.detected,
        right_hand_detected=skeleton.right_hand.detected,
        pose_detected=skeleton.pose.detected,
        face_detected=skeleton.face.detected,
        landmark_visibility_mean=v_mean,
        landmark_visibility_min=v_min,
        completeness_ratio=present / possible,
    )
