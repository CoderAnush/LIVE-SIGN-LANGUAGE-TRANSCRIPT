"""Feature engineering configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from signverse.features.constants import FEATURE_SCHEMA_VERSION
from signverse.features.types import NormalizationMethod
from signverse.features.utils import default_config_path, load_yaml_mapping


class FeatureConfig(BaseModel):
    schema_version: str = FEATURE_SCHEMA_VERSION
    include_hands: bool = True
    include_pose: bool = True
    include_face: bool = True
    include_body: bool = True
    include_orientation: bool = True
    include_symmetry: bool = True
    include_relative: bool = True
    include_confidence: bool = True
    normalization: NormalizationMethod = NormalizationMethod.NONE
    minmax_min: float = 0.0
    minmax_max: float = 1.0
    zscore_eps: float = 1e-8
    scale_factor: float = 1.0
    fill_missing: float = 0.0
    cache_enabled: bool = True
    cache_capacity: int = Field(default=256, ge=1)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> FeatureConfig:
        section = data.get("features", data)
        if not isinstance(section, dict):
            section = {}
        return cls.model_validate(section)

    @classmethod
    def from_yaml(cls, path: Path | str) -> FeatureConfig:
        return cls.from_mapping(load_yaml_mapping(Path(path)))

    @classmethod
    def load_default(cls, repo_root: Path | None = None) -> FeatureConfig:
        path = default_config_path(repo_root)
        if path.is_file():
            return cls.from_yaml(path)
        return cls()

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")
