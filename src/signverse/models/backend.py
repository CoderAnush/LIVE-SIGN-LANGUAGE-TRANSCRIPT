"""Detect available compute backends."""

from __future__ import annotations

from enum import StrEnum


class TrainBackend(StrEnum):
    AUTO = "auto"
    PURE = "pure"
    TORCH = "torch"


def torch_available() -> bool:
    try:
        import torch  # type: ignore[import-not-found]  # noqa: F401

        return True
    except ImportError:
        return False


def resolve_backend(preferred: str | TrainBackend = TrainBackend.AUTO) -> TrainBackend:
    pref = TrainBackend(preferred)
    if pref is TrainBackend.PURE:
        return TrainBackend.PURE
    if pref is TrainBackend.TORCH:
        if not torch_available():
            raise RuntimeError(
                "Torch backend requested but PyTorch is not installed. "
                "pip install 'signverse[ml]' or use backend=pure"
            )
        return TrainBackend.TORCH
    # auto
    return TrainBackend.TORCH if torch_available() else TrainBackend.PURE
