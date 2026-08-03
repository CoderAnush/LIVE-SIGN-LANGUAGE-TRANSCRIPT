"""Mini-batch / bucket / length-aware batching."""

from __future__ import annotations

from signverse.sequences.config import SequenceConfig
from signverse.sequences.exceptions import SequenceBatchError
from signverse.sequences.masking import attention_mask_from_padding
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_batch import SequenceBatch
from signverse.sequences.padding import pad_matrix, resolve_pad_value
from signverse.sequences.types import PadMode


class SequenceBatcher:
    """Create SequenceBatch objects from TemporalSequence lists."""

    def __init__(self, config: SequenceConfig | None = None) -> None:
        self.config = config or SequenceConfig()

    def batch(
        self,
        sequences: list[TemporalSequence],
        *,
        batch_size: int | None = None,
        materialize: bool = True,
    ) -> list[SequenceBatch]:
        if not sequences:
            return []
        size = batch_size if batch_size is not None else self.config.batch_size
        if size < 1:
            raise SequenceBatchError("batch_size must be >= 1")

        if self.config.length_aware_batching:
            ordered = sorted(sequences, key=lambda s: s.true_length)
            groups = self._bucket_groups(ordered)
            batches: list[SequenceBatch] = []
            bid = 0
            for group in groups:
                for i in range(0, len(group), size):
                    chunk = group[i : i + size]
                    batches.append(self._make_batch(chunk, bid, materialize=materialize))
                    bid += 1
            return batches

        batches = []
        for i in range(0, len(sequences), size):
            chunk = sequences[i : i + size]
            batches.append(self._make_batch(chunk, i // size, materialize=materialize))
        return batches

    def _bucket_groups(self, ordered: list[TemporalSequence]) -> list[list[TemporalSequence]]:
        boundaries = sorted(self.config.bucket_boundaries)
        if not boundaries:
            return [ordered]
        groups: list[list[TemporalSequence]] = [[] for _ in range(len(boundaries) + 1)]
        for seq in ordered:
            placed = False
            for bi, bound in enumerate(boundaries):
                if seq.true_length <= bound:
                    groups[bi].append(seq)
                    placed = True
                    break
            if not placed:
                groups[-1].append(seq)
        return [g for g in groups if g]

    def _make_batch(
        self,
        chunk: list[TemporalSequence],
        batch_index: int,
        *,
        materialize: bool,
    ) -> SequenceBatch:
        # Align lengths within batch by re-padding to max true/padded
        max_t = max(s.length() for s in chunk)
        if self.config.max_length is not None:
            max_t = min(max_t, self.config.max_length)
        aligned = [self._align_sequence(s, max_t) for s in chunk]
        batch = SequenceBatch(
            batch_id=f"batch-{batch_index}",
            sequences=aligned,
        )
        if materialize:
            batch.materialize()
        return batch

    def _align_sequence(self, seq: TemporalSequence, target: int) -> TemporalSequence:
        if seq.length() == target:
            return seq
        pad_value = resolve_pad_value(self.config)
        # strip pad then re-pad pure real frames
        real_rows = [
            row
            for row, keep in zip(
                seq.values,
                seq.padding_mask or [True] * seq.true_length,
                strict=False,
            )
            if keep
        ]
        if not real_rows:
            real_rows = list(seq.values[: seq.true_length])
        values, pmask = pad_matrix(
            real_rows,
            target_length=target,
            pad_mode=self.config.pad_mode if self.config.pad_mode else PadMode.RIGHT,
            pad_value=pad_value,
        )
        true_len = sum(1 for m in pmask if m)
        data = seq.model_dump()
        data["values"] = values
        data["padding_mask"] = pmask
        data["attention_mask"] = attention_mask_from_padding(pmask)
        data["sequence_mask"] = list(pmask)
        data["true_length"] = true_len
        data["metadata"]["true_length"] = true_len
        data["metadata"]["padded_length"] = len(values)
        return TemporalSequence.model_validate(data)
