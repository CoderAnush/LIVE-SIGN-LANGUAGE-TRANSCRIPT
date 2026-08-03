"""Sequence sampling strategies (no training loops)."""

from __future__ import annotations

import random
from collections import defaultdict

from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.types import SampleStrategy


class SequenceSampler:
    """Select / order TemporalSequence lists."""

    def __init__(
        self,
        strategy: SampleStrategy = SampleStrategy.SEQUENTIAL,
        *,
        seed: int = 42,
    ) -> None:
        self.strategy = strategy
        self.seed = seed

    def sample(
        self,
        sequences: list[TemporalSequence],
        *,
        limit: int | None = None,
    ) -> list[TemporalSequence]:
        if not sequences:
            return []
        strategy = self.strategy
        if strategy is SampleStrategy.SEQUENTIAL:
            ordered = list(sequences)
        elif strategy is SampleStrategy.RANDOM:
            ordered = list(sequences)
            rng = random.Random(self.seed)
            rng.shuffle(ordered)
        elif strategy is SampleStrategy.DETERMINISTIC:
            ordered = sorted(sequences, key=lambda s: s.sequence_id)
        elif strategy is SampleStrategy.BALANCED:
            ordered = self._balanced(sequences)
        else:
            ordered = list(sequences)
        if limit is not None:
            return ordered[: max(0, limit)]
        return ordered

    def _balanced(self, sequences: list[TemporalSequence]) -> list[TemporalSequence]:
        """Round-robin by video_id buckets for roughly balanced sampling."""
        buckets: dict[str, list[TemporalSequence]] = defaultdict(list)
        for seq in sequences:
            key = seq.metadata.video_id or "unknown"
            buckets[key].append(seq)
        for key in buckets:
            buckets[key].sort(key=lambda s: s.sequence_id)
        keys = sorted(buckets.keys())
        rng = random.Random(self.seed)
        rng.shuffle(keys)
        result: list[TemporalSequence] = []
        pointers = dict.fromkeys(keys, 0)
        remaining = len(sequences)
        while remaining > 0:
            progress = False
            for key in keys:
                idx = pointers[key]
                bucket = buckets[key]
                if idx < len(bucket):
                    result.append(bucket[idx])
                    pointers[key] = idx + 1
                    remaining -= 1
                    progress = True
            if not progress:
                break
        return result
