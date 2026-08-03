"""Optimizer factories (torch)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from signverse.models.config import OptimizerConfig
from signverse.models.types import OptimizerName
from signverse.models.utils import require_torch


def build_optimizer(parameters: Iterator[Any] | Any, config: OptimizerConfig) -> Any:
    torch = require_torch()
    params = list(parameters)
    name = config.name
    if name is OptimizerName.ADAM:
        return torch.optim.Adam(
            params, lr=config.lr, weight_decay=config.weight_decay, betas=config.betas
        )
    if name is OptimizerName.ADAMW:
        return torch.optim.AdamW(
            params, lr=config.lr, weight_decay=config.weight_decay, betas=config.betas
        )
    if name is OptimizerName.SGD:
        return torch.optim.SGD(
            params,
            lr=config.lr,
            momentum=config.momentum,
            weight_decay=config.weight_decay,
        )
    if name is OptimizerName.RMSPROP:
        return torch.optim.RMSprop(
            params,
            lr=config.lr,
            weight_decay=config.weight_decay,
            momentum=config.momentum,
        )
    raise ValueError(f"Unsupported optimizer: {name}")
