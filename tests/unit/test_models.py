"""Phase 8 baseline RNN platform tests (pure backend default)."""

from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from signverse.models.backends.pure_rnn import PureBaselineRNN
from signverse.models.config import BaselineRNNConfig, TrainConfig
from signverse.models.datasets import TemporalSequenceDataset, toy_sequences
from signverse.models.exporters import ModelExporter
from signverse.models.metrics import compute_classification_metrics
from signverse.models.registry import ModelRegistry
from signverse.models.trainer import Trainer
from signverse.presentation.cli.main import app

runner = CliRunner()


def _tiny_config(tmp_path: Path, epochs: int = 8) -> TrainConfig:
    return TrainConfig(
        backend="pure",
        epochs=epochs,
        batch_size=4,
        seed=0,
        device="cpu",  # type: ignore[arg-type]
        checkpoint_dir=str(tmp_path / "ckpts"),
        early_stopping_patience=None,
        model=BaselineRNNConfig(
            input_size=8,
            hidden_size=32,
            num_layers=1,
            num_classes=5,
            dropout=0.0,
        ),
        optimizer={"name": "adam", "lr": 0.05},  # type: ignore[arg-type]
    )


def test_metrics() -> None:
    m = compute_classification_metrics([0, 1, 1, 0], [0, 1, 0, 0], num_classes=2)
    assert m.accuracy == 0.75
    assert len(m.confusion_matrix) == 2
    assert len(m.per_class_accuracy) == 2


def test_model_forward_pure() -> None:
    model = PureBaselineRNN(
        BaselineRNNConfig(input_size=8, hidden_size=16, num_layers=1, num_classes=5),
        seed=0,
    )
    x = [[0.1 * i + 0.01 * j for j in range(8)] for i in range(10)]
    logits = model.forward_logits(x, 10)
    assert len(logits) == 5


def test_trainer_and_checkpoint(tmp_path: Path) -> None:
    cfg = _tiny_config(tmp_path, epochs=12)
    seqs, labels = toy_sequences(n=40, d=8, num_classes=5, seed=1)
    split = 32
    result = Trainer(cfg).fit(
        seqs[:split],
        labels[:split],
        val_sequences=seqs[split:],
        val_labels=labels[split:],
    )
    assert result.backend == "pure"
    assert result.best_checkpoint is not None
    assert Path(result.best_checkpoint).is_file()
    assert result.best_epoch >= 1
    assert result.best_accuracy >= 0.3

    result2 = Trainer(cfg).fit(
        seqs[:split],
        labels[:split],
        val_sequences=seqs[split:],
        val_labels=labels[split:],
        resume_from=result.latest_checkpoint or result.best_checkpoint,
    )
    assert result2.history


def test_dataset() -> None:
    seqs, labels = toy_sequences(n=6, t=5, d=4, num_classes=3)
    ds = TemporalSequenceDataset(seqs, labels, num_classes=3)
    assert len(ds) == 6
    item = ds[0]
    assert item["length"] == 5
    assert len(item["features"][0]) == 4


def test_export_pure(tmp_path: Path) -> None:
    cfg = _tiny_config(tmp_path, epochs=3)
    seqs, labels = toy_sequences(n=20, d=8, num_classes=5, seed=2)
    result = Trainer(cfg).fit(seqs, labels)
    assert result.best_checkpoint
    out = ModelExporter(cfg).export_from_checkpoint(
        result.best_checkpoint,
        tmp_path / "model.json",
    )
    assert out.is_file()
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["backend"] == "pure"


def test_registry_predict(tmp_path: Path) -> None:
    cfg = _tiny_config(tmp_path, epochs=6)
    reg = ModelRegistry(cfg)
    seqs, labels = toy_sequences(n=24, d=8, num_classes=5, seed=3)
    result = reg.train(seqs[:18], labels[:18], val_sequences=seqs[18:], val_labels=labels[18:])
    assert result.best_checkpoint
    metrics = reg.evaluate(seqs[18:], labels[18:], checkpoint=result.best_checkpoint)
    assert metrics.num_samples == 6
    preds = reg.predict(seqs[:2], checkpoint=result.best_checkpoint)
    assert len(preds) == 2
    assert "class_id" in preds[0]


def test_cli_train_evaluate(tmp_path: Path) -> None:
    ckpt_dir = tmp_path / "ckpts"
    cfg_path = tmp_path / "train.yaml"
    cfg_path.write_text(
        f"""
train:
  backend: pure
  epochs: 6
  batch_size: 4
  seed: 0
  device: cpu
  checkpoint_dir: {ckpt_dir.as_posix()}
  early_stopping_patience: null
  model:
    input_size: 8
    hidden_size: 32
    num_layers: 1
    num_classes: 5
    dropout: 0.0
  optimizer:
    name: adam
    lr: 0.05
  scheduler:
    name: none
  loss:
    name: cross_entropy
""",
        encoding="utf-8",
    )
    out = tmp_path / "result.json"
    train = runner.invoke(
        app,
        [
            "train",
            "-c",
            str(cfg_path),
            "-o",
            str(out),
            "--samples",
            "40",
            "--epochs",
            "6",
        ],
    )
    assert train.exit_code == 0, train.stdout + str(train.exception)
    assert out.is_file()
    best = ckpt_dir / "best.json"
    assert best.is_file()

    evaluate = runner.invoke(
        app,
        ["evaluate", "-c", str(cfg_path), "-k", str(best), "--samples", "16"],
    )
    assert evaluate.exit_code == 0, evaluate.stdout
    payload = json.loads(evaluate.stdout)
    assert "accuracy" in payload

    predict = runner.invoke(
        app,
        ["predict", "-c", str(cfg_path), "-k", str(best), "--samples", "2"],
    )
    assert predict.exit_code == 0, predict.stdout

    export = runner.invoke(
        app,
        [
            "export",
            "-c",
            str(cfg_path),
            "-k",
            str(best),
            "-o",
            str(tmp_path / "exp.json"),
            "-b",
            "pytorch",
        ],
    )
    assert export.exit_code == 0, export.stdout

    info = runner.invoke(app, ["model-info", "-c", str(cfg_path)])
    assert info.exit_code == 0, info.stdout
    meta = json.loads(info.stdout)
    assert meta["architecture"] == "baseline_rnn"
    assert meta["supported"]["bilstm"] is False
