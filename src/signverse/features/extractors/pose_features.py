"""Pose features from SkeletonGeometry."""

from __future__ import annotations

from signverse.features.extractors._common import pair, spec
from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureDtype, FeatureGroup
from signverse.geometry.models.geometry import SkeletonGeometry


def extract_pose_features(
    skeleton: SkeletonGeometry,
    *,
    fill: float = 0.0,
) -> tuple[list[tuple[str, float]], list[FeatureSpec]]:
    pose = skeleton.pose
    pairs: list[tuple[str, float]] = [
        pair("pose_detected", pose.detected, fill),
        pair("pose_shoulder_width", pose.shoulder_width, fill),
        pair("pose_hip_width", pose.hip_width, fill),
        pair("pose_angle_count", len(pose.angles), fill),
        pair("pose_bone_count", len(pose.bones), fill),
    ]
    degrees = [a.degrees for a in pose.angles if a.degrees is not None]
    pairs.append(
        pair("pose_angle_mean_deg", (sum(degrees) / len(degrees)) if degrees else None, fill)
    )
    by_name = {str(a.name): a.degrees for a in pose.angles if a.degrees is not None}
    for joint in (
        "left_elbow",
        "right_elbow",
        "left_shoulder",
        "right_shoulder",
        "left_hip",
        "right_hip",
        "neck",
        "head",
    ):
        pairs.append(pair(f"pose_ang_{joint}", by_name.get(joint), fill))
    return pairs, pose_feature_specs()


def pose_feature_specs() -> list[FeatureSpec]:
    specs = [
        spec(
            "pose_detected",
            description="Pose channel present",
            group=FeatureGroup.POSE,
            source="pose",
            dtype=FeatureDtype.BOOL,
        ),
        spec(
            "pose_shoulder_width",
            description="Shoulder width",
            group=FeatureGroup.DISTANCE,
            source="pose",
        ),
        spec("pose_hip_width", description="Hip width", group=FeatureGroup.DISTANCE, source="pose"),
        spec(
            "pose_angle_count",
            description="Pose angle count",
            group=FeatureGroup.ANGLE,
            source="pose",
        ),
        spec(
            "pose_bone_count", description="Pose bone count", group=FeatureGroup.POSE, source="pose"
        ),
        spec(
            "pose_angle_mean_deg",
            description="Mean pose angle",
            group=FeatureGroup.ANGLE,
            source="pose",
            units="deg",
        ),
    ]
    for joint in (
        "left_elbow",
        "right_elbow",
        "left_shoulder",
        "right_shoulder",
        "left_hip",
        "right_hip",
        "neck",
        "head",
    ):
        specs.append(
            spec(
                f"pose_ang_{joint}",
                description=f"Pose angle {joint}",
                group=FeatureGroup.ANGLE,
                source="pose",
                units="deg",
            )
        )
    return specs
