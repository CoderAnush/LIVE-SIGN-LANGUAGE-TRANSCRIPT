"""Sequence-level statistics helpers."""

from __future__ import annotations

from signverse.sequences.models.sequence_statistics import SequenceStatistics


def compute_sequence_statistics(
    values: list[list[float]],
    *,
    true_length: int,
    padding_mask: list[bool] | None = None,
) -> SequenceStatistics:
    padded = len(values)
    dim = len(values[0]) if values else 0
    flat: list[float] = []
    if padding_mask:
        for row, keep in zip(values, padding_mask, strict=False):
            if keep:
                flat.extend(row)
    else:
        for row in values[:true_length]:
            flat.extend(row)
    if not flat:
        return SequenceStatistics(
            true_length=true_length,
            padded_length=padded,
            feature_dim=dim,
            pad_ratio=(1.0 - (true_length / padded)) if padded else 0.0,
        )
    mean_abs = sum(abs(v) for v in flat) / len(flat)
    return SequenceStatistics(
        true_length=true_length,
        padded_length=padded,
        feature_dim=dim,
        pad_ratio=(1.0 - (true_length / padded)) if padded else 0.0,
        mean_abs=mean_abs,
        value_min=min(flat),
        value_max=max(flat),
    )
