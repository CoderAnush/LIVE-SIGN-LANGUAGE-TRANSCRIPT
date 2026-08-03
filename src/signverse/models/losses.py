"""Loss factories (torch)."""

from __future__ import annotations

from typing import Any

from signverse.models.config import LossConfig
from signverse.models.types import LossName
from signverse.models.utils import require_torch


def build_loss(config: LossConfig, *, device: Any | None = None) -> Any:
    torch = require_torch()
    nn = torch.nn
    weight = None
    if config.class_weights is not None:
        weight = torch.tensor(config.class_weights, dtype=torch.float32)
        if device is not None:
            weight = weight.to(device)
    smoothing = float(config.label_smoothing)
    if config.name is LossName.WEIGHTED_CROSS_ENTROPY:
        if weight is None:
            raise ValueError("weighted_cross_entropy requires class_weights")
        return nn.CrossEntropyLoss(weight=weight, label_smoothing=smoothing)
    return nn.CrossEntropyLoss(weight=weight, label_smoothing=smoothing)
