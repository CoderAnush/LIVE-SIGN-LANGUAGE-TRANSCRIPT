"""Orientation features from hands/pose/face geometry."""

from __future__ import annotations

from signverse.features.extractors._common import pair, spec
from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureGroup
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.orientation import Orientation3D


def _orient(prefix: str, o: Orientation3D | None, fill: float) -> list[tuple[str, float]]:
    if o is None:
        return [
            pair(f"{prefix}_yaw", None, fill),
            pair(f"{prefix}_pitch", None, fill),
            pair(f"{prefix}_roll", None, fill),
            pair(f"{prefix}_nx", None, fill),
            pair(f"{prefix}_ny", None, fill),
            pair(f"{prefix}_nz", None, fill),
        ]
    return [
        pair(f"{prefix}_yaw", o.yaw, fill),
        pair(f"{prefix}_pitch", o.pitch, fill),
        pair(f"{prefix}_roll", o.roll, fill),
        pair(f"{prefix}_nx", o.normal_x, fill),
        pair(f"{prefix}_ny", o.normal_y, fill),
        pair(f"{prefix}_nz", o.normal_z, fill),
    ]


def extract_orientation_features(
    skeleton: SkeletonGeometry,
    *,
    fill: float = 0.0,
) -> tuple[list[tuple[str, float]], list[FeatureSpec]]:
    pairs: list[tuple[str, float]] = []
    pairs.extend(_orient("ori_left_palm", skeleton.left_hand.palm_orientation, fill))
    pairs.extend(_orient("ori_right_palm", skeleton.right_hand.palm_orientation, fill))
    pairs.extend(_orient("ori_body", skeleton.pose.body_orientation, fill))
    pairs.extend(_orient("ori_head", skeleton.face.head_orientation, fill))
    return pairs, orientation_feature_specs()


def orientation_feature_specs() -> list[FeatureSpec]:
    specs: list[FeatureSpec] = []
    for prefix, source in (
        ("ori_left_palm", "left_hand.palm"),
        ("ori_right_palm", "right_hand.palm"),
        ("ori_body", "pose.body"),
        ("ori_head", "face.head"),
    ):
        for axis in ("yaw", "pitch", "roll", "nx", "ny", "nz"):
            units = "deg" if axis in {"yaw", "pitch", "roll"} else "unit"
            specs.append(
                spec(
                    f"{prefix}_{axis}",
                    description=f"{prefix} {axis}",
                    group=FeatureGroup.ORIENTATION,
                    source=source,
                    units=units,
                )
            )
    return specs
