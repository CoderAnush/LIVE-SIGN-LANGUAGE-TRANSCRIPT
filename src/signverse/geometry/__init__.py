"""Skeletal geometry engine (Phase 5) — pure geometry, no ML feature vectors."""

from __future__ import annotations

from signverse.geometry.cache import GeometryCache
from signverse.geometry.config import GeometryConfig
from signverse.geometry.constants import GEOMETRY_SCHEMA_VERSION
from signverse.geometry.exporter import GeometryExporter
from signverse.geometry.geometry_engine import GeometryEngine
from signverse.geometry.models import (
    BodyOrientation,
    BoneLength,
    BoneVector,
    FaceGeometry,
    FingerSpread,
    FingerState,
    GeometryStatistics,
    HandGeometry,
    HandOrientation,
    HeadOrientation,
    JointAngle,
    PalmOrientation,
    PoseGeometry,
    RelativeCoordinate,
    SkeletonGeometry,
)
from signverse.geometry.registry import GeometryRegistry
from signverse.geometry.validator import GeometryValidationReport, GeometryValidator

__all__ = [
    "GEOMETRY_SCHEMA_VERSION",
    "BodyOrientation",
    "BoneLength",
    "BoneVector",
    "FaceGeometry",
    "FingerSpread",
    "FingerState",
    "GeometryCache",
    "GeometryConfig",
    "GeometryEngine",
    "GeometryExporter",
    "GeometryRegistry",
    "GeometryStatistics",
    "GeometryValidationReport",
    "GeometryValidator",
    "HandGeometry",
    "HandOrientation",
    "HeadOrientation",
    "JointAngle",
    "PalmOrientation",
    "PoseGeometry",
    "RelativeCoordinate",
    "SkeletonGeometry",
]
