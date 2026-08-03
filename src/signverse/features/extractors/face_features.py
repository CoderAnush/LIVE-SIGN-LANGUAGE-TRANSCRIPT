"""Face features from SkeletonGeometry."""

from __future__ import annotations

from signverse.features.extractors._common import pair, spec
from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureDtype, FeatureGroup
from signverse.geometry.models.geometry import SkeletonGeometry


def extract_face_features(
    skeleton: SkeletonGeometry,
    *,
    fill: float = 0.0,
) -> tuple[list[tuple[str, float]], list[FeatureSpec]]:
    face = skeleton.face
    pairs: list[tuple[str, float]] = [pair("face_detected", face.detected, fill)]
    head = face.head_orientation
    if head is not None:
        pairs.extend(
            [
                pair("face_head_yaw", head.yaw, fill),
                pair("face_head_pitch", head.pitch, fill),
                pair("face_head_roll", head.roll, fill),
            ]
        )
    else:
        pairs.extend(
            [
                pair("face_head_yaw", None, fill),
                pair("face_head_pitch", None, fill),
                pair("face_head_roll", None, fill),
            ]
        )
    return pairs, face_feature_specs()


def face_feature_specs() -> list[FeatureSpec]:
    return [
        spec(
            "face_detected",
            description="Face geometry present",
            group=FeatureGroup.FACE,
            source="face",
            dtype=FeatureDtype.BOOL,
        ),
        spec(
            "face_head_yaw",
            description="Head yaw",
            group=FeatureGroup.ORIENTATION,
            source="face",
            units="deg",
        ),
        spec(
            "face_head_pitch",
            description="Head pitch",
            group=FeatureGroup.ORIENTATION,
            source="face",
            units="deg",
        ),
        spec(
            "face_head_roll",
            description="Head roll",
            group=FeatureGroup.ORIENTATION,
            source="face",
            units="deg",
        ),
    ]
