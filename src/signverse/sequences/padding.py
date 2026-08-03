"""Padding utilities for temporal sequences."""

from __future__ import annotations

from signverse.sequences.config import SequenceConfig
from signverse.sequences.types import PadMode, PadValueMode


def resolve_pad_value(config: SequenceConfig) -> float:
    if config.pad_value_mode is PadValueMode.ZERO:
        return 0.0
    if config.pad_value_mode is PadValueMode.MASK:
        return config.pad_value
    return config.pad_value


def pad_matrix(
    values: list[list[float]],
    *,
    target_length: int,
    pad_mode: PadMode,
    pad_value: float,
) -> tuple[list[list[float]], list[bool]]:
    """Pad [T][D] to target_length. Returns values + padding_mask (True=real)."""
    true_len = len(values)
    if true_len == 0:
        dim = 0
        if target_length <= 0:
            return [], []
        zeros = [[pad_value] * dim for _ in range(target_length)]
        return zeros, [False] * target_length
    dim = len(values[0])
    if true_len > target_length:
        clipped = values[:target_length]
        return clipped, [True] * target_length
    n_pad = target_length - true_len
    pad_rows = [[pad_value] * dim for _ in range(n_pad)]
    if pad_mode is PadMode.LEFT:
        out = pad_rows + values
        mask = [False] * n_pad + [True] * true_len
    else:
        out = values + pad_rows
        mask = [True] * true_len + [False] * n_pad
    return out, mask


def pad_sequence_fields(
    frame_indices: list[int],
    timestamps: list[float | None],
    *,
    true_length: int,
    target_length: int,
    pad_mode: PadMode,
) -> tuple[list[int], list[float | None]]:
    """Pad index/timestamp arrays to target (pad tokens use -1 / None)."""
    indices = list(frame_indices[:true_length])
    stamps: list[float | None] = (
        list(timestamps[:true_length]) if timestamps else [None] * true_length
    )
    while len(stamps) < true_length:
        stamps.append(None)
    n_pad = max(0, target_length - true_length)
    if n_pad == 0:
        return indices[:target_length], stamps[:target_length]
    pad_idx = [-1] * n_pad
    pad_ts: list[float | None] = [None] * n_pad
    if pad_mode is PadMode.LEFT:
        return pad_idx + indices, pad_ts + stamps
    return indices + pad_idx, stamps + pad_ts
