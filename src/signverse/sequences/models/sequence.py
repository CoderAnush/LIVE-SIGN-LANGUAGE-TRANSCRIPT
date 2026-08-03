"""Canonical TemporalSequence model for RNN-ready tensors."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

from signverse.sequences.constants import SEQUENCE_SCHEMA_VERSION
from signverse.sequences.models.sequence_statistics import SequenceStatistics
from signverse.sequences.models.temporal_metadata import TemporalMetadata
from signverse.sequences.utils import utc_now


class TemporalSequence(BaseModel):
    """Fixed temporal unit consumed by future ML models only via this type.

    Layout:
      values: list[T][D]  (timesteps × feature dim)
      padding_mask: list[T] bool — True when timestep is real (not pad)
      attention_mask: list[T] float — typically 1.0 real / 0.0 pad
    """

    schema_version: str = SEQUENCE_SCHEMA_VERSION
    sequence_id: str
    values: list[list[float]] = Field(default_factory=list)
    feature_names: list[str] = Field(default_factory=list)
    frame_indices: list[int] = Field(default_factory=list)
    timestamps: list[float | None] = Field(default_factory=list)
    padding_mask: list[bool] = Field(default_factory=list)
    attention_mask: list[float] = Field(default_factory=list)
    sequence_mask: list[bool] = Field(default_factory=list)
    true_length: int = Field(default=0, ge=0)
    metadata: TemporalMetadata
    statistics: SequenceStatistics = Field(default_factory=SequenceStatistics)
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _consistent(self) -> TemporalSequence:
        t = len(self.values)
        if self.feature_names and self.values:
            d = len(self.values[0])
            if any(len(row) != d for row in self.values):
                raise ValueError("all feature rows must share feature dimension")
            if len(self.feature_names) != d:
                raise ValueError("feature_names length must match feature dim")
        if self.padding_mask and len(self.padding_mask) != t:
            raise ValueError("padding_mask length must match timesteps")
        if self.attention_mask and len(self.attention_mask) != t:
            raise ValueError("attention_mask length must match timesteps")
        if self.sequence_mask and len(self.sequence_mask) != t:
            raise ValueError("sequence_mask length must match timesteps")
        if self.frame_indices and len(self.frame_indices) not in {0, t, self.true_length}:
            # Allow frame_indices of true_length only (unpadded)
            if len(self.frame_indices) != self.true_length:
                raise ValueError("frame_indices length invalid for sequence")
        return self

    def length(self) -> int:
        """Padded timestep count."""
        return len(self.values)

    def feature_dim(self) -> int:
        if not self.values:
            return 0
        return len(self.values[0])

    def is_padded(self) -> bool:
        return self.length() > self.true_length
