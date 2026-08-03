"""Skeleton geometric normalization (scale/translation only — no ML)."""

from __future__ import annotations

from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.hands import HandGeometry
from signverse.geometry.models.joints import BoneLength, BoneVector, RelativeCoordinate
from signverse.geometry.utils import EPS


def _scale_hand(hand: HandGeometry, scale: float) -> HandGeometry:
    if scale <= EPS or not hand.detected:
        return hand
    bones = [
        BoneVector(
            name=b.name,
            dx=b.dx / scale,
            dy=b.dy / scale,
            dz=b.dz / scale,
            length=(b.length / scale) if b.length is not None else None,
            side=b.side,
            unit_x=b.unit_x,
            unit_y=b.unit_y,
            unit_z=b.unit_z,
            attributes=b.attributes,
        )
        for b in hand.bones
    ]
    lengths = [
        BoneLength(name=bl.name, length=bl.length / scale, side=bl.side, attributes=bl.attributes)
        for bl in hand.bone_lengths
    ]
    relatives = [
        RelativeCoordinate(
            x=p.x / scale,
            y=p.y / scale,
            z=p.z / scale,
            frame=p.frame,
            attributes=p.attributes,
        )
        for p in hand.relative_points
    ]
    spread = hand.spread
    if spread is not None:
        spread = spread.model_copy(
            update={
                "index_middle": (spread.index_middle / scale)
                if spread.index_middle is not None
                else None,
                "middle_ring": (spread.middle_ring / scale)
                if spread.middle_ring is not None
                else None,
                "ring_pinky": (spread.ring_pinky / scale)
                if spread.ring_pinky is not None
                else None,
                "thumb_index": (spread.thumb_index / scale)
                if spread.thumb_index is not None
                else None,
            }
        )
    return hand.model_copy(
        update={
            "bones": bones,
            "bone_lengths": lengths,
            "relative_points": relatives,
            "spread": spread,
            "palm_width": (hand.palm_width / scale) if hand.palm_width is not None else None,
            "hand_span": (hand.hand_span / scale) if hand.hand_span is not None else None,
            "thumb_index_distance": (hand.thumb_index_distance / scale)
            if hand.thumb_index_distance is not None
            else None,
        }
    )


def reference_scale(skeleton: SkeletonGeometry) -> float | None:
    """Prefer shoulder width, then hand span, for scale normalization."""
    if skeleton.pose.shoulder_width and skeleton.pose.shoulder_width > EPS:
        return skeleton.pose.shoulder_width
    for hand in (skeleton.left_hand, skeleton.right_hand):
        if hand.hand_span and hand.hand_span > EPS:
            return hand.hand_span
        if hand.palm_width and hand.palm_width > EPS:
            return hand.palm_width
    return None


def normalize_skeleton(
    skeleton: SkeletonGeometry,
    *,
    scale: bool = True,
    translation: bool = True,
) -> SkeletonGeometry:
    """Normalize metric lengths/vectors; angles unchanged.

    Translation normalization is applied to relative coordinates already expressed
    vs wrist/origin — nothing temporal is performed.
    """
    del translation  # relative coords already origin-centered in engine
    out = skeleton
    if scale:
        ref = reference_scale(skeleton)
        if ref is not None and ref > EPS:
            left = _scale_hand(out.left_hand, ref)
            right = _scale_hand(out.right_hand, ref)
            pose = out.pose
            if pose.detected:
                pose_bones = [
                    BoneVector(
                        name=b.name,
                        dx=b.dx / ref,
                        dy=b.dy / ref,
                        dz=b.dz / ref,
                        length=(b.length / ref) if b.length is not None else None,
                        side=b.side,
                        unit_x=b.unit_x,
                        unit_y=b.unit_y,
                        unit_z=b.unit_z,
                        attributes=b.attributes,
                    )
                    for b in pose.bones
                ]
                pose_lengths = [
                    BoneLength(
                        name=bl.name,
                        length=bl.length / ref,
                        side=bl.side,
                        attributes=bl.attributes,
                    )
                    for bl in pose.bone_lengths
                ]
                pose = pose.model_copy(
                    update={
                        "bones": pose_bones,
                        "bone_lengths": pose_lengths,
                        "shoulder_width": (pose.shoulder_width / ref)
                        if pose.shoulder_width is not None
                        else None,
                        "hip_width": (pose.hip_width / ref) if pose.hip_width is not None else None,
                    }
                )
            out = out.model_copy(
                update={
                    "left_hand": left,
                    "right_hand": right,
                    "pose": pose,
                    "normalized": True,
                    "attributes": {**out.attributes, "scale_reference": ref},
                }
            )
            return out
    return out.model_copy(update={"normalized": bool(scale or out.normalized)})
