"""Body-level aggregate features (static)."""

from __future__ import annotations

from signverse.features.extractors._common import pair, spec
from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureGroup
from signverse.geometry.models.geometry import SkeletonGeometry


def extract_body_features(
    skeleton: SkeletonGeometry,
    *,
    fill: float = 0.0,
) -> tuple[list[tuple[str, float]], list[FeatureSpec]]:
    stats = skeleton.statistics
    pairs: list[tuple[str, float]] = [
        pair("body_joint_angle_count", stats.joint_angle_count, fill),
        pair("body_bone_vector_count", stats.bone_vector_count, fill),
        pair("body_completeness", stats.completeness_ratio, fill),
        pair("body_geometry_normalized", skeleton.normalized, fill),
        pair(
            "body_shoulder_hip_ratio",
            (
                (skeleton.pose.shoulder_width / skeleton.pose.hip_width)
                if skeleton.pose.shoulder_width
                and skeleton.pose.hip_width
                and skeleton.pose.hip_width != 0
                else None
            ),
            fill,
        ),
    ]
    return pairs, body_feature_specs()


def body_feature_specs() -> list[FeatureSpec]:
    return [
        spec(
            "body_joint_angle_count",
            description="Geometry joint angle count",
            group=FeatureGroup.BODY,
            source="statistics",
        ),
        spec(
            "body_bone_vector_count",
            description="Geometry bone count",
            group=FeatureGroup.BODY,
            source="statistics",
        ),
        spec(
            "body_completeness",
            description="Channel completeness ratio",
            group=FeatureGroup.BODY,
            source="statistics",
            lo=0,
            hi=1,
        ),
        spec(
            "body_geometry_normalized",
            description="Geometry scale-normalized",
            group=FeatureGroup.BODY,
            source="skeleton",
        ),
        spec(
            "body_shoulder_hip_ratio",
            description="Shoulder/hip width ratio",
            group=FeatureGroup.BODY,
            source="pose",
        ),
    ]
