"""Early stopping helper."""

from __future__ import annotations


class EarlyStopping:
    """Stop when monitored metric stops improving (higher is better by default)."""

    def __init__(
        self,
        patience: int | None = 5,
        *,
        min_delta: float = 0.0,
        mode: str = "max",
    ) -> None:
        self.patience = patience
        self.min_delta = min_delta
        self.mode = mode
        self.best: float | None = None
        self.bad_epochs = 0
        self.should_stop = False

    def step(self, value: float) -> bool:
        if self.patience is None:
            return False
        if self.best is None:
            self.best = value
            self.bad_epochs = 0
            return False
        improved = (
            value > self.best + self.min_delta
            if self.mode == "max"
            else value < self.best - self.min_delta
        )
        if improved:
            self.best = value
            self.bad_epochs = 0
            return False
        self.bad_epochs += 1
        if self.bad_epochs >= self.patience:
            self.should_stop = True
            return True
        return False
