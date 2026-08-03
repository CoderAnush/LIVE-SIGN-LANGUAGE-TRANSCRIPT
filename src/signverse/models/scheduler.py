"""LR scheduler factories (torch)."""

from __future__ import annotations

from typing import Any

from signverse.models.config import SchedulerConfig
from signverse.models.types import SchedulerName
from signverse.models.utils import require_torch


def build_scheduler(optimizer: Any, config: SchedulerConfig) -> Any | None:
    torch = require_torch()
    name = config.name
    if name is SchedulerName.NONE:
        return None
    if name is SchedulerName.STEP:
        return torch.optim.lr_scheduler.StepLR(
            optimizer, step_size=config.step_size, gamma=config.gamma
        )
    if name is SchedulerName.COSINE:
        return torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer, T_max=config.t_max, eta_min=config.min_lr
        )
    if name is SchedulerName.PLATEAU:
        return torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer,
            mode="min",
            factor=config.plateau_factor,
            patience=config.plateau_patience,
            min_lr=config.min_lr,
        )
    raise ValueError(f"Unsupported scheduler: {name}")


def step_scheduler(scheduler: Any | None, *, metric: float | None = None) -> None:
    if scheduler is None:
        return
    torch = require_torch()
    if isinstance(scheduler, torch.optim.lr_scheduler.ReduceLROnPlateau):
        if metric is None:
            return
        scheduler.step(metric)
    else:
        scheduler.step()
