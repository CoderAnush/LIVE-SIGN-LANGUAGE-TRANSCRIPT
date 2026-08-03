"""Pure math helpers for skeletal geometry (stdlib only — no ML arrays)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from signverse.application.config import resolve_repo_root
from signverse.geometry.constants import EPS
from signverse.geometry.exceptions import GeometryConfigError
from signverse.perception.models.landmark import Landmark, LandmarkList


@dataclass(frozen=True, slots=True)
class Vec3:
    x: float
    y: float
    z: float = 0.0

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def is_finite(self) -> bool:
        return math.isfinite(self.x) and math.isfinite(self.y) and math.isfinite(self.z)


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise GeometryConfigError(f"Geometry config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise GeometryConfigError(f"Geometry config root must be a mapping: {path}")
    return data


def default_config_path(repo_root: Path | None = None) -> Path:
    root = repo_root or resolve_repo_root()
    return root / "configs" / "geometry" / "default.yaml"


def landmark_to_vec(lm: Landmark) -> Vec3:
    return Vec3(lm.x, lm.y, lm.z)


def get_point(landmarks: LandmarkList, index: int) -> Vec3 | None:
    item = landmarks.by_index(index)
    if item is None:
        return None
    return landmark_to_vec(item)


def sub(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(a.x - b.x, a.y - b.y, a.z - b.z)


def add(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(a.x + b.x, a.y + b.y, a.z + b.z)


def scale(a: Vec3, s: float) -> Vec3:
    return Vec3(a.x * s, a.y * s, a.z * s)


def midpoint(a: Vec3, b: Vec3) -> Vec3:
    return scale(add(a, b), 0.5)


def dot(a: Vec3, b: Vec3) -> float:
    return a.x * b.x + a.y * b.y + a.z * b.z


def cross(a: Vec3, b: Vec3) -> Vec3:
    return Vec3(
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x,
    )


def norm(a: Vec3) -> float:
    return math.sqrt(a.x * a.x + a.y * a.y + a.z * a.z)


def normalize(a: Vec3) -> Vec3 | None:
    n = norm(a)
    if n < EPS:
        return None
    return Vec3(a.x / n, a.y / n, a.z / n)


def distance(a: Vec3, b: Vec3) -> float:
    return norm(sub(a, b))


def angle_between(a: Vec3, b: Vec3) -> float | None:
    """Unsigned angle in radians between two direction vectors."""
    na = normalize(a)
    nb = normalize(b)
    if na is None or nb is None:
        return None
    cos_theta = max(-1.0, min(1.0, dot(na, nb)))
    return math.acos(cos_theta)


def joint_angle(a: Vec3, b: Vec3, c: Vec3) -> float | None:
    """Interior angle at joint B formed by points A–B–C (radians)."""
    return angle_between(sub(a, b), sub(c, b))


def radians_to_degrees(value: float | None) -> float | None:
    if value is None:
        return None
    return math.degrees(value)


def is_finite_number(value: float | None) -> bool:
    if value is None:
        return True
    return math.isfinite(value)


def yaw_pitch_roll_from_axes(
    forward: Vec3 | None,
    up: Vec3 | None = None,
) -> tuple[float | None, float | None, float | None]:
    """Derive approximate yaw/pitch/roll (degrees) from a forward vector.

    Conventions are geometric conveniences for later phases — not a full AHRS.
    yaw: rotation about +Y (atan2(x,z) when z available, else atan2(x,y plane)).
    pitch: elevation from horizontal.
    roll: from up vector if provided.
    """
    if forward is None:
        return None, None, None
    f = normalize(forward)
    if f is None:
        return None, None, None
    # Use image plane-ish: x right, y down (MediaPipe), z depth.
    yaw = math.degrees(math.atan2(f.x, max(EPS, abs(f.z)) if abs(f.z) > EPS else f.y))
    pitch = math.degrees(math.atan2(-f.y, math.sqrt(f.x * f.x + f.z * f.z) + EPS))
    roll: float | None = None
    if up is not None:
        u = normalize(up)
        if u is not None:
            roll = math.degrees(math.atan2(u.x, u.y))
    return yaw, pitch, roll
