"""Training loop for baseline RNN (pure or torch backend)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from signverse.models.backend import TrainBackend, resolve_backend
from signverse.models.backends.pure_rnn import pure_fit
from signverse.models.callbacks import CallbackList, HistoryCallback
from signverse.models.checkpoint import CheckpointManager
from signverse.models.config import TrainConfig
from signverse.models.early_stopping import EarlyStopping
from signverse.models.exceptions import ModelTrainError
from signverse.models.logger import TrainLogger
from signverse.sequences.models.sequence import TemporalSequence


@dataclass
class TrainResult:
    best_accuracy: float = 0.0
    best_epoch: int = 0
    history: list[dict[str, Any]] = field(default_factory=list)
    best_checkpoint: str | None = None
    latest_checkpoint: str | None = None
    stopped_early: bool = False
    backend: str = "pure"

    def to_dict(self) -> dict[str, Any]:
        return {
            "best_accuracy": self.best_accuracy,
            "best_epoch": self.best_epoch,
            "history": self.history,
            "best_checkpoint": self.best_checkpoint,
            "latest_checkpoint": self.latest_checkpoint,
            "stopped_early": self.stopped_early,
            "backend": self.backend,
        }


class Trainer:
    """Baseline RNN trainer (classification). No CTC / Bi-LSTM."""

    def __init__(self, config: TrainConfig | None = None) -> None:
        self.config = config or TrainConfig()
        self.backend = resolve_backend(getattr(self.config, "backend", "auto"))
        self.logger = TrainLogger(
            Path(self.config.checkpoint_dir) / "logs" if self.config.checkpoint_dir else None
        )
        self.checkpoints = CheckpointManager(self.config.checkpoint_dir)
        self.history_cb = HistoryCallback()
        self.callbacks = CallbackList([self.history_cb])

    def fit(
        self,
        train_sequences: list[TemporalSequence],
        train_labels: list[int],
        *,
        val_sequences: list[TemporalSequence] | None = None,
        val_labels: list[int] | None = None,
        resume_from: Path | str | None = None,
    ) -> TrainResult:
        if self.backend is TrainBackend.PURE:
            raw = pure_fit(
                self.config,
                train_sequences,
                train_labels,
                val_sequences=val_sequences,
                val_labels=val_labels,
                resume_from=resume_from,
            )
            return TrainResult(
                best_accuracy=float(raw["best_accuracy"]),
                best_epoch=int(raw["best_epoch"]),
                history=list(raw["history"]),
                best_checkpoint=raw.get("best_checkpoint"),
                latest_checkpoint=raw.get("latest_checkpoint"),
                stopped_early=bool(raw.get("stopped_early")),
                backend="pure",
            )
        return self._fit_torch(
            train_sequences,
            train_labels,
            val_sequences=val_sequences,
            val_labels=val_labels,
            resume_from=resume_from,
        )

    def _fit_torch(
        self,
        train_sequences: list[TemporalSequence],
        train_labels: list[int],
        *,
        val_sequences: list[TemporalSequence] | None,
        val_labels: list[int] | None,
        resume_from: Path | str | None,
    ) -> TrainResult:
        from signverse.models.datasets import TemporalSequenceDataset, make_dataloader
        from signverse.models.evaluator import Evaluator
        from signverse.models.losses import build_loss
        from signverse.models.models.baseline_rnn import BaselineRNN
        from signverse.models.optimizer import build_optimizer
        from signverse.models.scheduler import build_scheduler, step_scheduler
        from signverse.models.utils import require_torch, resolve_device, set_seed

        torch = require_torch()
        set_seed(self.config.seed)
        cfg = self.config
        device = resolve_device(cfg.device.value)
        if train_sequences:
            dim = train_sequences[0].feature_dim()
            if dim != cfg.model.input_size:
                cfg = cfg.model_copy(
                    update={"model": cfg.model.model_copy(update={"input_size": dim})}
                )
                self.config = cfg

        model = BaselineRNN(cfg.model).to(device)
        optimizer = build_optimizer(model.parameters(), cfg.optimizer)
        scheduler = build_scheduler(optimizer, cfg.scheduler)
        criterion = build_loss(cfg.loss, device=device)
        start_epoch = 1
        best_acc = -1.0
        best_epoch = 0
        best_path: str | None = None

        if resume_from is not None:
            payload = self.checkpoints.load(
                resume_from,
                model=model,
                optimizer=optimizer,
                scheduler=scheduler,
                map_location=str(device),
            )
            start_epoch = int(payload.get("epoch", 0)) + 1
            metrics = payload.get("metrics") or {}
            best_acc = float(metrics.get("val_accuracy", metrics.get("accuracy", -1.0)))
            best_epoch = int(payload.get("epoch", 0))

        train_ds = TemporalSequenceDataset(
            train_sequences, train_labels, num_classes=cfg.model.num_classes
        )
        train_loader = make_dataloader(
            train_ds,
            batch_size=cfg.batch_size,
            shuffle=True,
            num_workers=cfg.num_workers,
        )
        val_loader = None
        if val_sequences is not None and val_labels is not None:
            val_ds = TemporalSequenceDataset(
                val_sequences, val_labels, num_classes=cfg.model.num_classes
            )
            val_loader = make_dataloader(
                val_ds,
                batch_size=cfg.batch_size,
                shuffle=False,
                num_workers=cfg.num_workers,
            )

        use_amp = bool(cfg.amp) and device.type == "cuda"
        scaler = torch.amp.GradScaler("cuda", enabled=use_amp) if use_amp else None
        stopper = EarlyStopping(
            cfg.early_stopping_patience,
            min_delta=cfg.early_stopping_min_delta,
            mode="max",
        )
        evaluator = Evaluator(cfg)
        latest_path: str | None = None

        try:
            for epoch in range(start_epoch, cfg.epochs + 1):
                model.train()
                running_loss = 0.0
                n_batches = 0
                for batch in train_loader:
                    features = batch["features"].to(device)
                    lengths = batch["lengths"].to(device)
                    labels = batch["labels"].to(device)
                    optimizer.zero_grad(set_to_none=True)
                    if use_amp and scaler is not None:
                        with torch.amp.autocast("cuda"):
                            logits = model(features, lengths=lengths)
                            loss = criterion(logits, labels)
                        scaler.scale(loss).backward()
                        if cfg.grad_clip is not None:
                            scaler.unscale_(optimizer)
                            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
                        scaler.step(optimizer)
                        scaler.update()
                    else:
                        logits = model(features, lengths=lengths)
                        loss = criterion(logits, labels)
                        loss.backward()
                        if cfg.grad_clip is not None:
                            torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
                        optimizer.step()
                    running_loss += float(loss.detach().cpu())
                    n_batches += 1
                train_loss = running_loss / max(n_batches, 1)
                train_metrics = evaluator.evaluate_loader(model, train_loader, device=device)
                val_metrics = (
                    evaluator.evaluate_loader(model, val_loader, device=device)
                    if val_loader is not None
                    else train_metrics
                )
                step_scheduler(scheduler, metric=val_metrics.loss)
                record = {
                    "epoch": epoch,
                    "train_loss": train_loss,
                    "train_accuracy": train_metrics.accuracy,
                    "val_loss": val_metrics.loss,
                    "val_accuracy": val_metrics.accuracy,
                    "val_f1": val_metrics.f1_macro,
                    "lr": optimizer.param_groups[0]["lr"],
                    "backend": "torch",
                }
                if epoch % cfg.log_every == 0:
                    self.logger.log(record)
                self.callbacks.on_epoch_end(epoch, record)
                if epoch % cfg.save_every == 0:
                    latest = self.checkpoints.save(
                        "latest.pt",
                        model=model,
                        optimizer=optimizer,
                        scheduler=scheduler,
                        epoch=epoch,
                        metrics=record,
                        config=cfg.to_public_dict(),
                    )
                    latest_path = str(latest)
                if val_metrics.accuracy > best_acc:
                    best_acc = val_metrics.accuracy
                    best_epoch = epoch
                    best = self.checkpoints.save(
                        "best.pt",
                        model=model,
                        optimizer=optimizer,
                        scheduler=scheduler,
                        epoch=epoch,
                        metrics=record,
                        config=cfg.to_public_dict(),
                    )
                    best_path = str(best)
                if stopper.step(val_metrics.accuracy):
                    return TrainResult(
                        best_accuracy=max(best_acc, 0.0),
                        best_epoch=best_epoch,
                        history=list(self.history_cb.epochs),
                        best_checkpoint=best_path,
                        latest_checkpoint=latest_path,
                        stopped_early=True,
                        backend="torch",
                    )
        except Exception as exc:  # noqa: BLE001
            raise ModelTrainError(str(exc)) from exc

        return TrainResult(
            best_accuracy=max(best_acc, 0.0),
            best_epoch=best_epoch,
            history=list(self.history_cb.epochs),
            best_checkpoint=best_path,
            latest_checkpoint=latest_path,
            stopped_early=False,
            backend="torch",
        )
