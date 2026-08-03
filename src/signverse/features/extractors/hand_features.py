"""Hand features from SkeletonGeometry."""

from __future__ import annotations

from signverse.features.extractors._common import pair, spec
from signverse.features.models.feature_schema import FeatureSpec
from signverse.features.types import FeatureDtype, FeatureGroup
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.hands import HandGeometry


def _hand_channel(side: str, hand: HandGeometry, fill: float) -> list[tuple[str, float]]:
    prefix = f"hand_{side}"
    out: list[tuple[str, float]] = [
        pair(f"{prefix}_detected", hand.detected, fill),
        pair(f"{prefix}_palm_width", hand.palm_width, fill),
        pair(f"{prefix}_hand_span", hand.hand_span, fill),
        pair(f"{prefix}_thumb_index_dist", hand.thumb_index_distance, fill),
        pair(f"{prefix}_mirrored", hand.mirrored_to_canonical, fill),
    ]
    if hand.spread is not None:
        out.extend(
            [
                pair(f"{prefix}_spread_im", hand.spread.index_middle, fill),
                pair(f"{prefix}_spread_mr", hand.spread.middle_ring, fill),
                pair(f"{prefix}_spread_rp", hand.spread.ring_pinky, fill),
                pair(f"{prefix}_spread_ti", hand.spread.thumb_index, fill),
            ]
        )
    else:
        for suffix in ("im", "mr", "rp", "ti"):
            out.append(pair(f"{prefix}_spread_{suffix}", None, fill))
    # Average / count of joint angles (normalized representations — static only)
    degrees = [a.degrees for a in hand.angles if a.degrees is not None]
    out.append(pair(f"{prefix}_angle_count", len(hand.angles), fill))
    out.append(
        pair(f"{prefix}_angle_mean_deg", (sum(degrees) / len(degrees)) if degrees else None, fill)
    )
    out.append(pair(f"{prefix}_bone_count", len(hand.bones), fill))
    # Named common angles if present
    by_name = {str(a.name): a.degrees for a in hand.angles if a.degrees is not None}
    for joint in ("index_mcp", "index_pip", "middle_mcp", "thumb_ip", "wrist"):
        out.append(pair(f"{prefix}_ang_{joint}", by_name.get(joint), fill))
    # Finger extended estimates
    for finger in hand.fingers:
        fname = str(finger.finger)
        out.append(pair(f"{prefix}_finger_{fname}_extended", finger.extended_estimate, fill))
    return out


def extract_hand_features(
    skeleton: SkeletonGeometry,
    *,
    fill: float = 0.0,
) -> tuple[list[tuple[str, float]], list[FeatureSpec]]:
    pairs: list[tuple[str, float]] = []
    pairs.extend(_hand_channel("left", skeleton.left_hand, fill))
    pairs.extend(_hand_channel("right", skeleton.right_hand, fill))
    specs = hand_feature_specs()
    return pairs, specs


def hand_feature_specs() -> list[FeatureSpec]:
    specs: list[FeatureSpec] = []
    for side in ("left", "right"):
        p = f"hand_{side}"
        src = f"{side}_hand"
        specs.extend(
            [
                spec(
                    f"{p}_detected",
                    description="Hand detected",
                    group=FeatureGroup.HAND,
                    source=src,
                    dtype=FeatureDtype.BOOL,
                ),
                spec(
                    f"{p}_palm_width",
                    description="Palm width",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                    units="normalized",
                ),
                spec(
                    f"{p}_hand_span",
                    description="Hand span",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                    units="normalized",
                ),
                spec(
                    f"{p}_thumb_index_dist",
                    description="Thumb–index distance",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                ),
                spec(
                    f"{p}_mirrored",
                    description="Left-hand mirrored flag",
                    group=FeatureGroup.HAND,
                    source=src,
                    dtype=FeatureDtype.BOOL,
                ),
                spec(
                    f"{p}_spread_im",
                    description="Index–middle spread",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                ),
                spec(
                    f"{p}_spread_mr",
                    description="Middle–ring spread",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                ),
                spec(
                    f"{p}_spread_rp",
                    description="Ring–pinky spread",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                ),
                spec(
                    f"{p}_spread_ti",
                    description="Thumb–index spread",
                    group=FeatureGroup.DISTANCE,
                    source=src,
                ),
                spec(
                    f"{p}_angle_count",
                    description="Joint angle count",
                    group=FeatureGroup.ANGLE,
                    source=src,
                ),
                spec(
                    f"{p}_angle_mean_deg",
                    description="Mean joint angle degrees",
                    group=FeatureGroup.ANGLE,
                    source=src,
                    units="deg",
                ),
                spec(
                    f"{p}_bone_count",
                    description="Bone vector count",
                    group=FeatureGroup.HAND,
                    source=src,
                ),
            ]
        )
        for joint in ("index_mcp", "index_pip", "middle_mcp", "thumb_ip", "wrist"):
            specs.append(
                spec(
                    f"{p}_ang_{joint}",
                    description=f"{joint} angle",
                    group=FeatureGroup.ANGLE,
                    source=src,
                    units="deg",
                )
            )
        for finger in ("thumb", "index", "middle", "ring", "pinky"):
            specs.append(
                spec(
                    f"{p}_finger_{finger}_extended",
                    description=f"{finger} extended estimate",
                    group=FeatureGroup.HAND,
                    source=src,
                    dtype=FeatureDtype.BOOL,
                )
            )
    return specs
