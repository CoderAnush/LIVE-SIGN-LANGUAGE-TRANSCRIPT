"""Sequence layer configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, model_validator

from signverse.sequences.constants import SEQUENCE_SCHEMA_VERSION
from signverse.sequences.types import PadMode, PadValueMode, SampleStrategy, WindowMode
from signverse.sequences.utils import default_config_path, load_yaml_mapping


class SequenceConfig(BaseModel):
    """Configuration for temporal sequence construction (no ML)."""

    schema_version: str = SEQUENCE_SCHEMA_VERSION
    window_mode: WindowMode = WindowMode.SLIDING
    window_size: int = Field(default=32, ge=1)
    stride: int = Field(default=16, ge=1)
    min_length: int = Field(default=1, ge=1)
    max_length: int | None = Field(default=128, ge=1)
    pad_to: int | None = Field(
        default=None,
        ge=1,
        description="Fixed pad length; None uses max true length or max_length",
    )
    pad_mode: PadMode = PadMode.RIGHT
    pad_value_mode: PadValueMode = PadValueMode.ZERO
    pad_value: float = 0.0
    apply_padding: bool = True
    generate_masks: bool = True
    sample_strategy: SampleStrategy = SampleStrategy.SEQUENTIAL
    sample_seed: int = 42
    batch_size: int = Field(default=8, ge=1)
    bucket_boundaries: list[int] = Field(default_factory=lambda: [16, 32, 64, 128])
    length_aware_batching: bool = True
    drop_incomplete: bool = False
    cache_enabled: bool = True
    cache_capacity: int = Field(default=256, ge=1)
    require_monotonic_frames: bool = True
    require_unique_frames: bool = True
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _consistent(self) -> SequenceConfig:
        if self.max_length is not None and self.window_size > self.max_length:
            raise ValueError("window_size cannot exceed max_length")
        if self.pad_to is not None and self.window_size > self.pad_to:
            raise ValueError("window_size cannot exceed pad_to")
        return self

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> SequenceConfig:
        section = data.get("sequences", data)
        if not isinstance(section, dict):
            section = {}
        return cls.model_validate(section)

    @classmethod
    def from_yaml(cls, path: Path | str) -> SequenceConfig:
        return cls.from_mapping(load_yaml_mapping(Path(path)))

    @classmethod
    def load_default(cls, repo_root: Path | None = None) -> SequenceConfig:
        path = default_config_path(repo_root)
        if path.is_file():
            return cls.from_yaml(path)
        return cls()

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")
