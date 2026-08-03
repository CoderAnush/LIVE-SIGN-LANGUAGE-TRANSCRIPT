"""Perception configuration loaded from YAML (no hardcoding in call sites)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from signverse.perception.constants import PERCEPTION_SCHEMA_VERSION
from signverse.perception.types import ExecutionDevice, PerceptionBackendKind
from signverse.perception.utils import default_config_path, load_yaml_mapping


class PerceptionConfig(BaseModel):
    """Runtime knobs for landmark extraction backends."""

    schema_version: str = PERCEPTION_SCHEMA_VERSION
    backend: PerceptionBackendKind = PerceptionBackendKind.MEDIAPIPE_HOLISTIC
    min_detection_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    min_tracking_confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    model_complexity: int = Field(default=1, ge=0, le=2)
    max_num_hands: int = Field(default=2, ge=1, le=2)
    refine_face_landmarks: bool = False
    static_image_mode: bool = False
    enable_segmentation: bool = False
    device: ExecutionDevice = ExecutionDevice.CPU
    num_threads: int = Field(default=1, ge=1, le=64)
    cache_enabled: bool = True
    cache_capacity: int = Field(default=256, ge=1)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> PerceptionConfig:
        section = data.get("perception", data)
        if not isinstance(section, dict):
            section = {}
        return cls.model_validate(section)

    @classmethod
    def from_yaml(cls, path: Path | str) -> PerceptionConfig:
        return cls.from_mapping(load_yaml_mapping(Path(path)))

    @classmethod
    def load_default(cls, repo_root: Path | None = None) -> PerceptionConfig:
        path = default_config_path(repo_root)
        if path.is_file():
            return cls.from_yaml(path)
        return cls()

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


def resolve_perception_config_path(
    path: Path | str | None = None,
    *,
    repo_root: Path | None = None,
) -> Path:
    if path is not None:
        return Path(path)
    return default_config_path(repo_root)
