"""TemporalSequence dataset adapters (torch when available; pure helpers always)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from signverse.models.exceptions import ModelConfigError
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_statistics import SequenceStatistics
from signverse.sequences.models.temporal_metadata import TemporalMetadata


def toy_sequences(
    n: int = 32,
    t: int = 12,
    d: int = 8,
    num_classes: int = 5,
    seed: int = 0,
) -> tuple[list[TemporalSequence], list[int]]:
    """Deterministic toy sequences for overfitting / CLI smoke tests."""
    import random as pyrandom

    rng = pyrandom.Random(seed)
    sequences: list[TemporalSequence] = []
    labels: list[int] = []
    for i in range(n):
        label = i % num_classes
        base = float(label + 1)
        values = [
            [base + 0.01 * rng.random() + 0.05 * ti + 0.01 * di for di in range(d)]
            for ti in range(t)
        ]
        seq_id = f"toy-{i}"
        sequences.append(
            TemporalSequence(
                sequence_id=seq_id,
                values=values,
                feature_names=[f"f{j}" for j in range(d)],
                frame_indices=list(range(t)),
                timestamps=[float(x) for x in range(t)],
                padding_mask=[True] * t,
                attention_mask=[1.0] * t,
                sequence_mask=[True] * t,
                true_length=t,
                metadata=TemporalMetadata(
                    sequence_id=seq_id,
                    video_id="toy",
                    start_frame=0,
                    end_frame=t - 1,
                    true_length=t,
                    padded_length=t,
                    feature_dim=d,
                ),
                statistics=SequenceStatistics(true_length=t, padded_length=t, feature_dim=d),
            )
        )
        labels.append(label)
    return sequences, labels


class TemporalSequenceDataset:
    """Dataset of TemporalSequence + integer class labels.

    Behaves like a torch Dataset when torch is installed.
    """

    def __init__(
        self,
        sequences: Sequence[TemporalSequence],
        labels: Sequence[int],
        *,
        num_classes: int | None = None,
    ) -> None:
        if len(sequences) != len(labels):
            raise ModelConfigError("sequences and labels length must match")
        if not sequences:
            raise ModelConfigError("dataset cannot be empty")
        self.sequences = list(sequences)
        self.labels = [int(y) for y in labels]
        dims = {s.feature_dim() for s in self.sequences}
        if len(dims) != 1:
            raise ModelConfigError(f"inconsistent feature dims {dims}")
        self.feature_dim = next(iter(dims))
        self.num_classes = num_classes if num_classes is not None else (max(self.labels) + 1)
        if any(y < 0 or y >= self.num_classes for y in self.labels):
            raise ModelConfigError("label out of range for num_classes")

    def __len__(self) -> int:
        return len(self.sequences)

    def __getitem__(self, index: int) -> dict[str, Any]:
        seq = self.sequences[index]
        length = int(seq.true_length) if seq.true_length > 0 else len(seq.values)
        length = min(length, len(seq.values))
        mask = list(seq.padding_mask) if seq.padding_mask else [True] * length
        return {
            "features": [list(row) for row in seq.values],
            "length": length,
            "mask": mask,
            "label": self.labels[index],
            "sequence_id": seq.sequence_id,
        }


def collate_sequences(batch: list[dict[str, Any]]) -> dict[str, Any]:
    from signverse.models.utils import require_torch

    torch = require_torch()
    max_t = max(len(item["features"]) for item in batch)
    dim = len(batch[0]["features"][0])
    bsz = len(batch)
    features = torch.zeros(bsz, max_t, dim, dtype=torch.float32)
    mask = torch.zeros(bsz, max_t, dtype=torch.bool)
    lengths = torch.zeros(bsz, dtype=torch.long)
    labels = torch.zeros(bsz, dtype=torch.long)
    ids: list[str] = []
    for i, item in enumerate(batch):
        t = len(item["features"])
        features[i, :t] = torch.tensor(item["features"], dtype=torch.float32)
        m = item["mask"]
        mask[i, : min(t, len(m))] = torch.tensor(m[:t], dtype=torch.bool)
        lengths[i] = int(item["length"])
        labels[i] = int(item["label"])
        ids.append(str(item["sequence_id"]))
    return {
        "features": features,
        "mask": mask,
        "lengths": lengths,
        "labels": labels,
        "sequence_ids": ids,
    }


def make_dataloader(
    dataset: TemporalSequenceDataset,
    *,
    batch_size: int,
    shuffle: bool = True,
    num_workers: int = 0,
) -> Any:
    from signverse.models.utils import require_torch

    torch = require_torch()
    return torch.utils.data.DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=num_workers,
        collate_fn=collate_sequences,
    )
