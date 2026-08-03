"""Lightweight local inference helpers (not production ONNX/TRT runtime)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.models.config import TrainConfig
from signverse.models.predictor import Predictor
from signverse.sequences.models.sequence import TemporalSequence


class InferenceSession:
    """Local torch inference wrapper for baseline RNN benchmarking."""

    def __init__(
        self,
        checkpoint: Path | str,
        config: TrainConfig | None = None,
        *,
        class_names: list[str] | None = None,
    ) -> None:
        self.predictor = Predictor(config=config, class_names=class_names)
        self.predictor.load_checkpoint(checkpoint)

    def run(self, sequences: list[TemporalSequence]) -> list[dict[str, Any]]:
        return self.predictor.predict(sequences)
