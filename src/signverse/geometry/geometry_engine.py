"""GeometryEngine — HolisticLandmarks → SkeletonGeometry (no ML)."""

from __future__ import annotations

from signverse.geometry.calculators.angles import (
    hand_joint_specs,
    make_joint_angle,
    pose_joint_specs,
)
from signverse.geometry.calculators.distances import joint_distance
from signverse.geometry.calculators.handedness import normalize_hand_geometry
from signverse.geometry.calculators.kinematics import relative_to_origin
from signverse.geometry.calculators.orientation import (
    body_orientation,
    hand_orientation_from_palm,
    head_orientation,
    palm_orientation,
)
from signverse.geometry.calculators.symmetry import compute_symmetry
from signverse.geometry.calculators.vectors import bone_length_from_vector, bone_vector
from signverse.geometry.config import GeometryConfig
from signverse.geometry.constants import (
    FACE_LEFT_EYE_OUTER,
    FACE_NOSE_TIP,
    FACE_RIGHT_EYE_OUTER,
    HAND_INDEX,
    HAND_MIDDLE,
    HAND_PINKY,
    HAND_RING,
    HAND_THUMB,
    HAND_WRIST,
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
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.hands import FingerSpread, FingerState, HandGeometry
from signverse.geometry.models.joints import BoneLength, BoneVector, JointAngle
from signverse.geometry.models.pose import FaceGeometry, PoseGeometry
from signverse.geometry.normalization import normalize_skeleton
from signverse.geometry.statistics import compute_statistics
from signverse.geometry.types import BodySide, FingerName, HandSide, JointName
from signverse.geometry.utils import get_point, landmark_to_vec, sub
from signverse.perception.models.hand import HandLandmarks
from signverse.perception.models.holistic import HolisticLandmarks


class GeometryEngine:
    """Transform canonical landmarks into canonical skeletal geometry."""

    def __init__(self, config: GeometryConfig | None = None) -> None:
        self.config = config or GeometryConfig()

    def compute(self, landmarks: HolisticLandmarks) -> SkeletonGeometry:
        left = (
            self._hand(landmarks.left_hand, HandSide.LEFT)
            if self.config.compute_hands
            else HandGeometry(side=HandSide.LEFT)
        )
        right = (
            self._hand(landmarks.right_hand, HandSide.RIGHT)
            if self.config.compute_hands
            else HandGeometry(side=HandSide.RIGHT)
        )
        if self.config.mirror_left_to_right_canonical:
            left = normalize_hand_geometry(left, mirror_left=True)

        pose = self._pose(landmarks) if self.config.compute_pose else PoseGeometry()
        face = self._face(landmarks) if self.config.compute_face else FaceGeometry()

        meta = landmarks.metadata
        skeleton = SkeletonGeometry(
            frame_index=meta.frame_index if meta else None,
            video_id=meta.video_id if meta else None,
            left_hand=left,
            right_hand=right,
            pose=pose,
            face=face,
        )
        skeleton = skeleton.model_copy(
            update={"symmetry_score": compute_symmetry(skeleton)}
        )
        if self.config.normalize_scale or self.config.normalize_translation:
            skeleton = normalize_skeleton(
                skeleton,
                scale=self.config.normalize_scale,
                translation=self.config.normalize_translation,
            )
        stats = compute_statistics(skeleton, source=landmarks)
        return skeleton.model_copy(update={"statistics": stats})

    def _hand(self, hand: HandLandmarks, side: HandSide) -> HandGeometry:
        if not hand.detected or len(hand.landmarks) == 0:
            return HandGeometry(side=side, detected=False)
        pts = hand.landmarks
        angles: list[JointAngle] = []
        for name, i, j, k in hand_joint_specs():
            ang = make_joint_angle(
                name,
                get_point(pts, i),
                get_point(pts, j),
                get_point(pts, k),
                side=BodySide(side.value) if side in (HandSide.LEFT, HandSide.RIGHT) else None,
                in_degrees=self.config.angles_in_degrees,
            )
            if ang is not None:
                angles.append(ang)

        bone_pairs: list[tuple[str, int, int]] = [
            ("thumb_1", 0, 1),
            ("thumb_2", 1, 2),
            ("thumb_3", 2, 3),
            ("index_1", 0, 5),
            ("index_2", 5, 6),
            ("index_3", 6, 7),
            ("middle_1", 0, 9),
            ("middle_2", 9, 10),
            ("middle_3", 10, 11),
            ("ring_1", 0, 13),
            ("ring_2", 13, 14),
            ("ring_3", 14, 15),
            ("pinky_1", 0, 17),
            ("pinky_2", 17, 18),
            ("pinky_3", 18, 19),
        ]
        bones: list[BoneVector] = []
        lengths: list[BoneLength] = []
        for bone_name, ia, ib in bone_pairs:
            vec = bone_vector(bone_name, get_point(pts, ia), get_point(pts, ib), side=side.value)
            if vec is not None:
                bones.append(vec)
                bl = bone_length_from_vector(vec)
                if bl is not None:
                    lengths.append(bl)

        wrist = get_point(pts, HAND_WRIST)
        index_tip = get_point(pts, HAND_INDEX[3])
        pinky_tip = get_point(pts, HAND_PINKY[3])
        index_mcp = get_point(pts, HAND_INDEX[0])
        pinky_mcp = get_point(pts, HAND_PINKY[0])
        thumb_tip = get_point(pts, HAND_THUMB[3])
        middle_mcp = get_point(pts, HAND_MIDDLE[0])
        ring_mcp = get_point(pts, HAND_RING[0])

        palm = palm_orientation(wrist, index_mcp, pinky_mcp, side=side)
        forward = None
        if wrist is not None and middle_mcp is not None:
            forward = sub(middle_mcp, wrist)
        orientation = hand_orientation_from_palm(palm, side=side, forward=forward)

        relatives = []
        if wrist is not None:
            for lm in pts.landmarks:
                relatives.append(relative_to_origin(landmark_to_vec(lm), wrist))

        fingers = self._finger_states(side, angles)
        spread = FingerSpread(
            side=side,
            index_middle=joint_distance(index_mcp, middle_mcp),
            middle_ring=joint_distance(middle_mcp, ring_mcp),
            ring_pinky=joint_distance(ring_mcp, pinky_mcp),
            thumb_index=joint_distance(thumb_tip, index_tip),
        )
        return HandGeometry(
            side=side,
            detected=True,
            angles=angles,
            bones=bones,
            bone_lengths=lengths,
            fingers=fingers,
            spread=spread,
            palm_width=joint_distance(index_mcp, pinky_mcp),
            hand_span=joint_distance(thumb_tip, pinky_tip),
            thumb_index_distance=joint_distance(thumb_tip, index_tip),
            orientation=orientation,
            palm_orientation=palm,
            relative_points=relatives,
        )

    def _finger_states(self, side: HandSide, angles: list[JointAngle]) -> list[FingerState]:
        groups: dict[FingerName, list[str]] = {
            FingerName.THUMB: ["thumb_"],
            FingerName.INDEX: ["index_"],
            FingerName.MIDDLE: ["middle_"],
            FingerName.RING: ["ring_"],
            FingerName.PINKY: ["pinky_"],
        }
        states: list[FingerState] = []
        for finger, prefixes in groups.items():
            finger_angles = [
                a for a in angles if any(str(a.name).startswith(p) for p in prefixes)
            ]
            extended = None
            if finger_angles:
                # Rough: average MCP/PIP flexion closer to 180° ↔ more extended.
                degs = [a.degrees for a in finger_angles if a.degrees is not None]
                if degs:
                    extended = (sum(degs) / len(degs)) > 140.0
            states.append(
                FingerState(
                    finger=finger,
                    side=side,
                    angles=finger_angles,
                    extended_estimate=extended,
                )
            )
        return states

    def _pose(self, landmarks: HolisticLandmarks) -> PoseGeometry:
        if not landmarks.pose.detected or len(landmarks.pose.landmarks) == 0:
            return PoseGeometry(detected=False)
        pts = landmarks.pose.landmarks
        angles: list[JointAngle] = []
        for name, i, j, k, side in pose_joint_specs():
            ang = make_joint_angle(
                name,
                get_point(pts, i),
                get_point(pts, j),
                get_point(pts, k),
                side=side,
                in_degrees=self.config.angles_in_degrees,
            )
            if ang is not None:
                angles.append(ang)
        # Head angle using nose + shoulders
        neck = make_joint_angle(
            JointName.HEAD,
            get_point(pts, POSE_LEFT_SHOULDER),
            get_point(pts, POSE_NOSE),
            get_point(pts, POSE_RIGHT_SHOULDER),
            side=BodySide.CENTER,
            in_degrees=self.config.angles_in_degrees,
        )
        if neck is not None:
            angles.append(neck)

        bone_specs: list[tuple[str, int, int, BodySide | None]] = [
            ("upper_arm_left", POSE_LEFT_SHOULDER, POSE_LEFT_ELBOW, BodySide.LEFT),
            ("forearm_left", POSE_LEFT_ELBOW, POSE_LEFT_WRIST, BodySide.LEFT),
            ("upper_arm_right", POSE_RIGHT_SHOULDER, POSE_RIGHT_ELBOW, BodySide.RIGHT),
            ("forearm_right", POSE_RIGHT_ELBOW, POSE_RIGHT_WRIST, BodySide.RIGHT),
            ("shoulder_line", POSE_LEFT_SHOULDER, POSE_RIGHT_SHOULDER, BodySide.CENTER),
            ("hip_line", POSE_LEFT_HIP, POSE_RIGHT_HIP, BodySide.CENTER),
        ]
        bones: list[BoneVector] = []
        lengths: list[BoneLength] = []
        for bone_name, ia, ib, body_side in bone_specs:
            vec = bone_vector(bone_name, get_point(pts, ia), get_point(pts, ib), side=body_side)
            if vec is not None:
                bones.append(vec)
                bl = bone_length_from_vector(vec)
                if bl is not None:
                    lengths.append(bl)

        body = body_orientation(
            get_point(pts, POSE_LEFT_SHOULDER),
            get_point(pts, POSE_RIGHT_SHOULDER),
            get_point(pts, POSE_LEFT_HIP),
            get_point(pts, POSE_RIGHT_HIP),
        )
        return PoseGeometry(
            detected=True,
            angles=angles,
            bones=bones,
            bone_lengths=lengths,
            body_orientation=body,
            shoulder_width=joint_distance(
                get_point(pts, POSE_LEFT_SHOULDER),
                get_point(pts, POSE_RIGHT_SHOULDER),
            ),
            hip_width=joint_distance(
                get_point(pts, POSE_LEFT_HIP),
                get_point(pts, POSE_RIGHT_HIP),
            ),
        )

    def _face(self, landmarks: HolisticLandmarks) -> FaceGeometry:
        if not landmarks.face.detected or len(landmarks.face.landmarks) == 0:
            return FaceGeometry(detected=False)
        pts = landmarks.face.landmarks
        head = head_orientation(
            get_point(pts, FACE_NOSE_TIP),
            get_point(pts, FACE_LEFT_EYE_OUTER),
            get_point(pts, FACE_RIGHT_EYE_OUTER),
        )
        return FaceGeometry(detected=True, head_orientation=head)
