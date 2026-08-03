"""Prediction helpers for TemporalSequence inputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.models.backends.pure_math import argmax, softmax
from signverse.models.backends.pure_rnn import PureBaselineRNN, pure_load_checkpoint
from signverse.models.config import TrainConfig
from signverse.sequences.models.sequence import TemporalSequence


class Predictor:
    """Baseline RNN class prediction (not production inference runtime)."""

    def __init__(
        self,
        model: Any | None = None,
        config: TrainConfig | None = None,
        *,
        class_names: list[str] | None = None,
    ) -> None:
        self.config = config or TrainConfig()
        self.model = model
        self.class_names = class_names
        self._backend = "pure"
        self._device: Any = None

    def load_checkpoint(self, path: Path | str) -> None:
        p = Path(path)
        if p.suffix == ".json":
            model = PureBaselineRNN(self.config.model, seed=self.config.seed)
            pure_load_checkpoint(p, model)
            self.model = model
            self._backend = "pure"
            return
        from signverse.models.checkpoint import CheckpointManager
        from signverse.models.models.baseline_rnn import BaselineRNN
        from signverse.models.utils import resolve_device

        device = resolve_device(self.config.device.value)
        model = BaselineRNN(self.config.model).to(device)
        CheckpointManager(self.config.checkpoint_dir).load(
            path, model=model, map_location=str(device)
        )
        model.eval()
        self.model = model
        self._backend = "torch"
        self._device = device

    def predict(
        self,
        sequences: list[TemporalSequence],
        *,
        return_probs: bool = True,
    ) -> list[dict[str, Any]]:
        if self.model is None:
            raise RuntimeError("Model not loaded; call load_checkpoint or pass model=")
        if isinstance(self.model, PureBaselineRNN):
            return self._predict_pure(sequences, return_probs=return_probs)
        return self._predict_torch(sequences, return_probs=return_probs)

    def _predict_pure(
        self, sequences: list[TemporalSequence], *, return_probs: bool
    ) -> list[dict[str, Any]]:
        model = self.model
        assert isinstance(model, PureBaselineRNN)
        results: list[dict[str, Any]] = []
        for seq in sequences:
            length = seq.true_length if seq.true_length > 0 else len(seq.values)
            length = min(length, len(seq.values))
            logits = model.forward_logits(seq.values, length)
            probs = softmax(logits)
            cid = argmax(probs)
            name = (
                self.class_names[cid]
                if self.class_names and 0 <= cid < len(self.class_names)
                else str(cid)
            )
            item: dict[str, Any] = {
                "sequence_id": seq.sequence_id,
                "class_id": cid,
                "class_name": name,
            }
            if return_probs:
                item["probabilities"] = probs
            results.append(item)
        return results

    def _predict_torch(
        self, sequences: list[TemporalSequence], *, return_probs: bool
    ) -> list[dict[str, Any]]:
        from signverse.models.datasets import TemporalSequenceDataset, collate_sequences
        from signverse.models.utils import require_torch

        torch = require_torch()
        model = self.model
        if model is None:
            raise RuntimeError("Model not loaded")
        labels = [0] * len(sequences)
        ds = TemporalSequenceDataset(
            sequences, labels, num_classes=self.config.model.num_classes
        )
        batch = collate_sequences([ds[i] for i in range(len(ds))])
        device = self._device if self._device is not None else next(model.parameters()).device
        features = batch["features"].to(device)
        lengths = batch["lengths"].to(device)
        model.eval()
        with torch.no_grad():
            logits = model(features, lengths=lengths)
            probs = torch.softmax(logits, dim=-1)
            pred_ids = logits.argmax(dim=-1)
        results: list[dict[str, Any]] = []
        for i in range(len(sequences)):
            cid = int(pred_ids[i].item())
            name = (
                self.class_names[cid]
                if self.class_names and 0 <= cid < len(self.class_names)
                else str(cid)
            )
            item: dict[str, Any] = {
                "sequence_id": sequences[i].sequence_id,
                "class_id": cid,
                "class_name": name,
            }
            if return_probs:
                item["probabilities"] = [float(x) for x in probs[i].cpu().tolist()]
            results.append(item)
        return results
