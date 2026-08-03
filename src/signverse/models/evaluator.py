"""Model evaluation on TemporalSequence datasets."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.models.backend import TrainBackend, resolve_backend
from signverse.models.backends.pure_rnn import PureBaselineRNN, pure_evaluate, pure_load_checkpoint
from signverse.models.config import TrainConfig
from signverse.models.metrics import ClassificationMetrics
from signverse.sequences.models.sequence import TemporalSequence


class Evaluator:
    def __init__(self, config: TrainConfig | None = None) -> None:
        self.config = config or TrainConfig()
        self.backend = resolve_backend(getattr(self.config, "backend", "auto"))

    def evaluate_loader(
        self,
        model: Any,
        loader: Any,
        *,
        device: Any | None = None,
    ) -> ClassificationMetrics:
        from signverse.models.losses import build_loss
        from signverse.models.metrics import compute_classification_metrics
        from signverse.models.utils import require_torch, resolve_device

        torch = require_torch()
        dev = device if device is not None else resolve_device(self.config.device.value)
        model.eval()
        criterion = build_loss(self.config.loss, device=dev)
        y_true: list[int] = []
        y_pred: list[int] = []
        total_loss = 0.0
        n_batches = 0
        with torch.no_grad():
            for batch in loader:
                features = batch["features"].to(dev)
                lengths = batch["lengths"].to(dev)
                labels = batch["labels"].to(dev)
                logits = model(features, lengths=lengths)
                loss = criterion(logits, labels)
                total_loss += float(loss.detach().cpu())
                n_batches += 1
                preds = logits.argmax(dim=-1)
                y_true.extend(int(x) for x in labels.cpu().tolist())
                y_pred.extend(int(x) for x in preds.cpu().tolist())
        avg_loss = total_loss / max(n_batches, 1)
        return compute_classification_metrics(
            y_true,
            y_pred,
            num_classes=self.config.model.num_classes,
            loss=avg_loss,
        )

    def evaluate(
        self,
        model: Any,
        sequences: list[TemporalSequence],
        labels: list[int],
        *,
        device: Any | None = None,
    ) -> ClassificationMetrics:
        if isinstance(model, PureBaselineRNN):
            return pure_evaluate(model, sequences, labels)
        from signverse.models.datasets import TemporalSequenceDataset, make_dataloader

        ds = TemporalSequenceDataset(sequences, labels, num_classes=self.config.model.num_classes)
        loader = make_dataloader(
            ds,
            batch_size=self.config.batch_size,
            shuffle=False,
            num_workers=self.config.num_workers,
        )
        return self.evaluate_loader(model, loader, device=device)

    def evaluate_checkpoint(
        self,
        checkpoint: Path | str,
        sequences: list[TemporalSequence],
        labels: list[int],
    ) -> ClassificationMetrics:
        path = Path(checkpoint)
        if path.suffix == ".json" or self.backend is TrainBackend.PURE:
            model = PureBaselineRNN(self.config.model, seed=self.config.seed)
            pure_load_checkpoint(path, model)
            return pure_evaluate(model, sequences, labels)
        from signverse.models.checkpoint import CheckpointManager
        from signverse.models.models.baseline_rnn import BaselineRNN
        from signverse.models.utils import resolve_device

        device = resolve_device(self.config.device.value)
        model = BaselineRNN(self.config.model).to(device)
        CheckpointManager(self.config.checkpoint_dir).load(
            checkpoint, model=model, map_location=str(device)
        )
        return self.evaluate(model, sequences, labels, device=device)
