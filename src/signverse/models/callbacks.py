"""Callback hooks for training lifecycle."""

from __future__ import annotations

from typing import Any, Protocol


class TrainCallback(Protocol):
    def on_epoch_end(self, epoch: int, metrics: dict[str, Any]) -> None: ...


class CallbackList:
    def __init__(self, callbacks: list[TrainCallback] | None = None) -> None:
        self.callbacks = list(callbacks or [])

    def on_epoch_end(self, epoch: int, metrics: dict[str, Any]) -> None:
        for cb in self.callbacks:
            cb.on_epoch_end(epoch, metrics)


class HistoryCallback:
    def __init__(self) -> None:
        self.epochs: list[dict[str, Any]] = []

    def on_epoch_end(self, epoch: int, metrics: dict[str, Any]) -> None:
        row = {"epoch": epoch, **metrics}
        self.epochs.append(row)
