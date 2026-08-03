"""Training and model configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from signverse.models.constants import MODEL_SCHEMA_VERSION
from signverse.models.types import (
    DevicePreference,
    LossName,
    OptimizerName,
    RNNActivation,
    SchedulerName,
)
from signverse.models.utils import default_config_path, load_yaml_mapping


class BaselineRNNConfig(BaseModel):
    input_size: int = Field(default=8, ge=1)
    hidden_size: int = Field(default=64, ge=1)
    num_layers: int = Field(default=1, ge=1)
    num_classes: int = Field(default=5, ge=2)
    dropout: float = Field(default=0.1, ge=0.0, le=1.0)
    nonlinearity: RNNActivation = RNNActivation.TANH
    batch_first: bool = True
    bidirectional: bool = False  # Phase 8 vanilla RNN only


class OptimizerConfig(BaseModel):
    name: OptimizerName = OptimizerName.ADAM
    lr: float = Field(default=1e-3, gt=0)
    weight_decay: float = Field(default=0.0, ge=0)
    momentum: float = Field(default=0.9, ge=0)
    betas: tuple[float, float] = (0.9, 0.999)


class SchedulerConfig(BaseModel):
    name: SchedulerName = SchedulerName.NONE
    step_size: int = Field(default=10, ge=1)
    gamma: float = Field(default=0.5, gt=0)
    t_max: int = Field(default=50, ge=1)
    min_lr: float = Field(default=1e-6, ge=0)
    plateau_factor: float = Field(default=0.5, gt=0)
    plateau_patience: int = Field(default=3, ge=0)


class LossConfig(BaseModel):
    name: LossName = LossName.CROSS_ENTROPY
    class_weights: list[float] | None = None
    label_smoothing: float = Field(default=0.0, ge=0.0, le=1.0)


class TrainConfig(BaseModel):
    schema_version: str = MODEL_SCHEMA_VERSION
    backend: str = "auto"  # auto | pure | torch
    model: BaselineRNNConfig = Field(default_factory=BaselineRNNConfig)
    optimizer: OptimizerConfig = Field(default_factory=OptimizerConfig)
    scheduler: SchedulerConfig = Field(default_factory=SchedulerConfig)
    loss: LossConfig = Field(default_factory=LossConfig)
    epochs: int = Field(default=5, ge=1)
    batch_size: int = Field(default=8, ge=1)
    grad_clip: float | None = Field(default=1.0, ge=0)
    amp: bool = False
    seed: int = 42
    device: DevicePreference = DevicePreference.CPU
    checkpoint_dir: str = "artifacts/checkpoints/baseline_rnn"
    save_every: int = Field(default=1, ge=1)
    early_stopping_patience: int | None = Field(default=5, ge=1)
    early_stopping_min_delta: float = 0.0
    log_every: int = Field(default=1, ge=1)
    num_workers: int = Field(default=0, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> TrainConfig:
        section = data.get("train", data.get("model", data))
        if not isinstance(section, dict):
            section = {}
        # Allow nested baseline under models:
        if "baseline_rnn" in data and "model" not in section:
            merged = dict(section)
            merged["model"] = data["baseline_rnn"]
            section = merged
        return cls.model_validate(section)

    @classmethod
    def from_yaml(cls, path: Path | str) -> TrainConfig:
        return cls.from_mapping(load_yaml_mapping(Path(path)))

    @classmethod
    def load_default(cls, repo_root: Path | None = None) -> TrainConfig:
        path = default_config_path(repo_root)
        if path.is_file():
            return cls.from_yaml(path)
        return cls()

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


# Alias
ModelConfig = TrainConfig
