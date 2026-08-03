"""Batched sequences for mini-batch / bucket assembly."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.utils import utc_now


class SequenceBatch(BaseModel):
    """Mini-batch of TemporalSequence items (same feature dim after pad)."""

    batch_id: str
    sequences: list[TemporalSequence] = Field(default_factory=list)
    batch_size: int = Field(default=0, ge=0)
    max_length: int = Field(default=0, ge=0)
    feature_dim: int = Field(default=0, ge=0)
    # Tensor-like stacked views (optional materialization)
    values: list[list[list[float]]] = Field(
        default_factory=list,
        description="[B][T][D] when materialized",
    )
    padding_mask: list[list[bool]] = Field(default_factory=list)
    attention_mask: list[list[float]] = Field(default_factory=list)
    lengths: list[int] = Field(default_factory=list)
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _sync(self) -> SequenceBatch:
        self.batch_size = len(self.sequences)
        if self.sequences:
            self.feature_dim = self.sequences[0].feature_dim()
            self.max_length = max(s.length() for s in self.sequences)
            if not self.lengths:
                self.lengths = [s.true_length for s in self.sequences]
        return self

    def materialize(self) -> SequenceBatch:
        """Stack sequence tensors into batch-level arrays."""
        if not self.sequences:
            self.values = []
            self.padding_mask = []
            self.attention_mask = []
            return self
        max_t = max(s.length() for s in self.sequences)
        dim = self.sequences[0].feature_dim()
        values: list[list[list[float]]] = []
        pads: list[list[bool]] = []
        att: list[list[float]] = []
        for seq in self.sequences:
            rows = [list(row) for row in seq.values]
            pmask = list(seq.padding_mask) if seq.padding_mask else [True] * seq.true_length
            amask = (
                list(seq.attention_mask)
                if seq.attention_mask
                else [1.0 if m else 0.0 for m in pmask]
            )
            # Ensure length max_t
            while len(rows) < max_t:
                rows.append([0.0] * dim)
                pmask.append(False)
                amask.append(0.0)
            values.append(rows[:max_t])
            pads.append(pmask[:max_t])
            att.append(amask[:max_t])
        self.values = values
        self.padding_mask = pads
        self.attention_mask = att
        self.max_length = max_t
        self.feature_dim = dim
        self.lengths = [s.true_length for s in self.sequences]
        return self
