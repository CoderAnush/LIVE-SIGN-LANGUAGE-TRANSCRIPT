"""Geometry layer constants."""

from __future__ import annotations

GEOMETRY_SCHEMA_VERSION = "1.0.0"

# MediaPipe Hands indices (canonical channel layout from perception)
HAND_WRIST = 0
HAND_THUMB = (1, 2, 3, 4)
HAND_INDEX = (5, 6, 7, 8)
HAND_MIDDLE = (9, 10, 11, 12)
HAND_RING = (13, 14, 15, 16)
HAND_PINKY = (17, 18, 19, 20)

# MediaPipe Pose indices used for skeletal geometry
POSE_NOSE = 0
POSE_LEFT_SHOULDER = 11
POSE_RIGHT_SHOULDER = 12
POSE_LEFT_ELBOW = 13
POSE_RIGHT_ELBOW = 14
POSE_LEFT_WRIST = 15
POSE_RIGHT_WRIST = 16
POSE_LEFT_HIP = 23
POSE_RIGHT_HIP = 24
POSE_LEFT_EAR = 7
POSE_RIGHT_EAR = 8

# Face subset for head orientation (nose tip + eye outer corners when available)
FACE_NOSE_TIP = 1
FACE_LEFT_EYE_OUTER = 33
FACE_RIGHT_EYE_OUTER = 263

DEFAULT_CONFIG_RELATIVE = "configs/geometry/default.yaml"
EPS = 1e-9
