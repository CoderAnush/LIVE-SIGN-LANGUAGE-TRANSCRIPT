"""Mask construction for sequences (padding / attention / sequence)."""

from __future__ import annotations

from signverse.sequences.types import MaskKind


def padding_mask_from_length(true_length: int, padded_length: int) -> list[bool]:
    """True for real frames, False for pad (right-padded)."""
    if padded_length < true_length:
        return [True] * padded_length
    return [True] * true_length + [False] * (padded_length - true_length)


def attention_mask_from_padding(padding_mask: list[bool]) -> list[float]:
    """1.0 for real, 0.0 for pad — future Attention compatibility."""
    return [1.0 if flag else 0.0 for flag in padding_mask]


def sequence_mask_from_padding(padding_mask: list[bool]) -> list[bool]:
    """Same as padding_mask; alias for decoder-style sequence masks."""
    return list(padding_mask)


def build_masks(
    padding_mask: list[bool],
    *,
    kinds: set[MaskKind] | None = None,
) -> dict[str, list[bool] | list[float]]:
    wanted = kinds or {MaskKind.PADDING, MaskKind.SEQUENCE, MaskKind.ATTENTION}
    out: dict[str, list[bool] | list[float]] = {}
    if MaskKind.PADDING in wanted:
        out["padding_mask"] = list(padding_mask)
    if MaskKind.SEQUENCE in wanted:
        out["sequence_mask"] = sequence_mask_from_padding(padding_mask)
    if MaskKind.ATTENTION in wanted:
        out["attention_mask"] = attention_mask_from_padding(padding_mask)
    return out
