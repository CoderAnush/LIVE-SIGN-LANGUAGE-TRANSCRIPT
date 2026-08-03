"""Feature vector models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator


class FeatureVector(BaseModel):
    """Ordered numeric feature vector (ML-ready, not temporal)."""

    names: list[str] = Field(default_factory=list)
    values: list[float] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _aligned(self) -> FeatureVector:
        if len(self.names) != len(self.values):
            raise ValueError("names and values length must match")
        return self

    def dimension(self) -> int:
        return len(self.values)

    def as_dict(self) -> dict[str, float]:
        return dict(zip(self.names, self.values, strict=True))

    def get(self, name: str, default: float = 0.0) -> float:
        try:
            idx = self.names.index(name)
        except ValueError:
            return default
        return self.values[idx]
