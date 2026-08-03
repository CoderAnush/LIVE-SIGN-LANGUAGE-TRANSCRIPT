"""Geometry layer enumerations."""

from __future__ import annotations

from enum import StrEnum


class HandSide(StrEnum):
    LEFT = "left"
    RIGHT = "right"
    UNKNOWN = "unknown"


class BodySide(StrEnum):
    LEFT = "left"
    RIGHT = "right"
    CENTER = "center"


class JointName(StrEnum):
    # Hand
    THUMB_CMC = "thumb_cmc"
    THUMB_MCP = "thumb_mcp"
    THUMB_IP = "thumb_ip"
    INDEX_MCP = "index_mcp"
    INDEX_PIP = "index_pip"
    INDEX_DIP = "index_dip"
    MIDDLE_MCP = "middle_mcp"
    MIDDLE_PIP = "middle_pip"
    MIDDLE_DIP = "middle_dip"
    RING_MCP = "ring_mcp"
    RING_PIP = "ring_pip"
    RING_DIP = "ring_dip"
    PINKY_MCP = "pinky_mcp"
    PINKY_PIP = "pinky_pip"
    PINKY_DIP = "pinky_dip"
    WRIST = "wrist"
    # Pose
    LEFT_ELBOW = "left_elbow"
    RIGHT_ELBOW = "right_elbow"
    LEFT_SHOULDER = "left_shoulder"
    RIGHT_SHOULDER = "right_shoulder"
    LEFT_HIP = "left_hip"
    RIGHT_HIP = "right_hip"
    NECK = "neck"
    HEAD = "head"


class BoneName(StrEnum):
    THUMB_1 = "thumb_1"
    THUMB_2 = "thumb_2"
    THUMB_3 = "thumb_3"
    INDEX_1 = "index_1"
    INDEX_2 = "index_2"
    INDEX_3 = "index_3"
    MIDDLE_1 = "middle_1"
    MIDDLE_2 = "middle_2"
    MIDDLE_3 = "middle_3"
    RING_1 = "ring_1"
    RING_2 = "ring_2"
    RING_3 = "ring_3"
    PINKY_1 = "pinky_1"
    PINKY_2 = "pinky_2"
    PINKY_3 = "pinky_3"
    FOREARM_LEFT = "forearm_left"
    FOREARM_RIGHT = "forearm_right"
    UPPER_ARM_LEFT = "upper_arm_left"
    UPPER_ARM_RIGHT = "upper_arm_right"
    SHOULDER_LINE = "shoulder_line"
    HIP_LINE = "hip_line"
    TORSO = "torso"


class FingerName(StrEnum):
    THUMB = "thumb"
    INDEX = "index"
    MIDDLE = "middle"
    RING = "ring"
    PINKY = "pinky"


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    WARNINGS = "warnings"


class ExportFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"
