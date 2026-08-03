"""Temporal metadata for sequences."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from signverse.sequences.constants import SEQUENCE_SCHEMA_VERSION
from signverse.sequences.types import PadMode, WindowMode
from signverse.sequences.utils import utc_now


class TemporalMetadata(BaseModel):
    """Metadata for a TemporalSequence (time axis only, no model fields)."""

    schema_version: str = SEQUENCE_SCHEMA_VERSION
    sequence_id: str
    video_id: str | None = None
    start_frame: int = Field(default=0, ge=0)
    end_frame: int = Field(default=0, ge=0)
    true_length: int = Field(default=0, ge=0)
    padded_length: int = Field(default=0, ge=0)
    feature_dim: int = Field(default=0, ge=0)
    window_mode: WindowMode = WindowMode.SLIDING
    stride: int | None = None
    window_size: int | None = None
    pad_mode: PadMode = PadMode.RIGHT
    feature_schema_version: str | None = None
    created_at: Any = Field(default_factory=utc_now)
    attributes: dict[str, Any] = Field(default_factory=dict)


# Alias requested by brief
SequenceMetadata = TemporalMetadata
