"""Frame sequence representation (ordered FrameFeatures views)."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

from signverse.features.models.frame_features import FrameFeatures


class FrameSequence(BaseModel):
    """Ordered series of FrameFeatures used as sequence-builder input."""

    video_id: str | None = None
    frames: list[FrameFeatures] = Field(default_factory=list)
    frame_indices: list[int] = Field(default_factory=list)
    timestamps: list[float | None] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _align(self) -> FrameSequence:
        n = len(self.frames)
        if not self.frame_indices and self.frames:
            self.frame_indices = [
                f.metadata.frame_index if f.metadata.frame_index is not None else i
                for i, f in enumerate(self.frames)
            ]
        if len(self.frame_indices) != n and n > 0:
            raise ValueError("frame_indices length must match frames")
        if self.timestamps and len(self.timestamps) != n:
            raise ValueError("timestamps length must match frames")
        if not self.timestamps:
            self.timestamps = [None] * n
        if self.video_id is None and self.frames:
            self.video_id = self.frames[0].metadata.video_id
        return self

    def length(self) -> int:
        return len(self.frames)

    def feature_dim(self) -> int:
        if not self.frames:
            return 0
        return self.frames[0].vector.dimension()
