"""Base model interface — torch required only when constructing modules."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseSequenceClassifier(ABC):
    """Sequence → class logits. Phase 8 baseline only (no CTC/attention)."""

    @property
    @abstractmethod
    def architecture_name(self) -> str:
        """Stable architecture identifier."""

    @abstractmethod
    def forward(
        self,
        x: Any,
        lengths: Any | None = None,
        mask: Any | None = None,
    ) -> Any:
        """Return class logits (B, num_classes)."""

    def count_parameters(self) -> int:
        params = getattr(self, "parameters", None)
        if params is None:
            return 0
        return sum(p.numel() for p in params() if getattr(p, "requires_grad", False))
