"""Model registry for baseline RNN platform."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.models.backend import TrainBackend, resolve_backend, torch_available
from signverse.models.backends.pure_rnn import PureBaselineRNN
from signverse.models.config import TrainConfig
from signverse.models.evaluator import Evaluator
from signverse.models.exporters import ModelExporter
from signverse.models.inference import InferenceSession
from signverse.models.predictor import Predictor
from signverse.models.trainer import Trainer
from signverse.models.types import ExportBackend
from signverse.sequences.models.sequence import TemporalSequence


class ModelRegistry:
    """Owns baseline RNN train / eval / predict / export entry points."""

    def __init__(self, config: TrainConfig | None = None) -> None:
        self.config = config or TrainConfig.load_default()
        self.backend = resolve_backend(getattr(self.config, "backend", "auto"))

    def load_config(self, path: Path | str | None = None) -> TrainConfig:
        if path is None:
            self.config = TrainConfig.load_default()
        else:
            self.config = TrainConfig.from_yaml(path)
        self.backend = resolve_backend(getattr(self.config, "backend", "auto"))
        return self.config

    def build_model(self) -> Any:
        if self.backend is TrainBackend.PURE:
            return PureBaselineRNN(self.config.model, seed=self.config.seed)
        from signverse.models.models.baseline_rnn import build_baseline_rnn

        return build_baseline_rnn(self.config.model)

    def train(
        self,
        train_sequences: list[TemporalSequence],
        train_labels: list[int],
        *,
        val_sequences: list[TemporalSequence] | None = None,
        val_labels: list[int] | None = None,
        resume_from: Path | str | None = None,
    ) -> Any:
        return Trainer(self.config).fit(
            train_sequences,
            train_labels,
            val_sequences=val_sequences,
            val_labels=val_labels,
            resume_from=resume_from,
        )

    def evaluate(
        self,
        sequences: list[TemporalSequence],
        labels: list[int],
        *,
        checkpoint: Path | str | None = None,
    ) -> Any:
        evaluator = Evaluator(self.config)
        if checkpoint is not None:
            return evaluator.evaluate_checkpoint(checkpoint, sequences, labels)
        model = self.build_model()
        return evaluator.evaluate(model, sequences, labels)

    def predict(
        self,
        sequences: list[TemporalSequence],
        *,
        checkpoint: Path | str,
    ) -> list[dict[str, Any]]:
        pred = Predictor(config=self.config)
        pred.load_checkpoint(checkpoint)
        return pred.predict(sequences)

    def export(
        self,
        checkpoint: Path | str,
        destination: Path | str,
        *,
        backend: ExportBackend | str = ExportBackend.PYTORCH,
    ) -> Path:
        return ModelExporter(self.config).export_from_checkpoint(
            checkpoint, destination, backend=backend
        )

    def session(self, checkpoint: Path | str) -> InferenceSession:
        return InferenceSession(checkpoint, config=self.config)

    def info(self) -> dict[str, Any]:
        return {
            "architecture": "baseline_rnn",
            "schema_version": self.config.schema_version,
            "backend": self.backend.value,
            "torch_available": torch_available(),
            "config": self.config.to_public_dict(),
            "supported": {
                "bilstm": False,
                "attention": False,
                "ctc": False,
                "transformer": False,
            },
            "owns": [
                "baseline_rnn",
                "trainer",
                "evaluator",
                "predictor",
                "checkpoints",
                "export",
            ],
        }
