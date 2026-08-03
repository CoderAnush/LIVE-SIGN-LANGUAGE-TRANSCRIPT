"""Geometry engine configuration (YAML only — no hardcoding at call sites)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from signverse.geometry.constants import GEOMETRY_SCHEMA_VERSION
from signverse.geometry.utils import default_config_path, load_yaml_mapping


class GeometryConfig(BaseModel):
    schema_version: str = GEOMETRY_SCHEMA_VERSION
    compute_hands: bool = True
    compute_pose: bool = True
    compute_face: bool = True
    normalize_scale: bool = True
    normalize_translation: bool = True
    mirror_left_to_right_canonical: bool = True
    angles_in_degrees: bool = True
    cache_enabled: bool = True
    cache_capacity: int = Field(default=256, ge=1)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> GeometryConfig:
        section = data.get("geometry", data)
        if not isinstance(section, dict):
            section = {}
        return cls.model_validate(section)

    @classmethod
    def from_yaml(cls, path: Path | str) -> GeometryConfig:
        return cls.from_mapping(load_yaml_mapping(Path(path)))

    @classmethod
    def load_default(cls, repo_root: Path | None = None) -> GeometryConfig:
        path = default_config_path(repo_root)
        if path.is_file():
            return cls.from_yaml(path)
        return cls()

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")
