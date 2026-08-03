"""Shuffle sequences (deterministic seed)."""

from __future__ import annotations

import random

from signverse.sequences.models.sequence import TemporalSequence


def shuffle_sequences(
    sequences: list[TemporalSequence],
    *,
    seed: int = 42,
) -> list[TemporalSequence]:
    ordered = list(sequences)
    rng = random.Random(seed)
    rng.shuffle(ordered)
    return ordered
