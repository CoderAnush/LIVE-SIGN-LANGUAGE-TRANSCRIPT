"""Sequence-level statistics (temporal axis only)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class SequenceStatistics(BaseModel):
    true_length: int = Field(default=0, ge=0)
    padded_length: int = Field(default=0, ge=0)
    feature_dim: int = Field(default=0, ge=0)
    pad_ratio: float = 0.0
    mean_abs: float = 0.0
    value_min: float = 0.0
    value_max: float = 0.0
    attributes: dict[str, Any] = Field(default_factory=dict)
