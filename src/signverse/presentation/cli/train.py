"""CLI: train / evaluate / predict / export for baseline RNN (Phase 8)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.models.config import TrainConfig
from signverse.models.datasets import toy_sequences
from signverse.models.registry import ModelRegistry
from signverse.models.types import ExportBackend

# Top-level command apps registered on main CLI


def _registry(config: Path | None) -> ModelRegistry:
    if config is not None:
        return ModelRegistry(TrainConfig.from_yaml(config))
    return ModelRegistry()


def register_train_commands(app: typer.Typer) -> None:
    @app.command("train")
    def train_cmd(
        output: Annotated[
            Path,
            typer.Option("--output", "-o", help="JSON path for train result summary"),
        ] = Path("artifacts/train_result.json"),
        config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
        epochs: Annotated[int | None, typer.Option("--epochs")] = None,
        samples: Annotated[int, typer.Option("--samples")] = 64,
        resume: Annotated[Path | None, typer.Option("--resume")] = None,
    ) -> None:
        """Train baseline RNN on toy TemporalSequence data (smoke / baseline)."""
        reg = _registry(config)
        if epochs is not None:
            reg.config = reg.config.model_copy(update={"epochs": epochs})
        try:
            seqs, labels = toy_sequences(
                n=samples,
                d=reg.config.model.input_size,
                num_classes=reg.config.model.num_classes,
                seed=reg.config.seed,
            )
            # 80/20 split
            split = max(1, int(0.8 * len(seqs)))
            result = reg.train(
                seqs[:split],
                labels[:split],
                val_sequences=seqs[split:],
                val_labels=labels[split:],
                resume_from=resume,
            )
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(
                json.dumps(result.to_dict(), indent=2, sort_keys=True, default=str) + "\n",
                encoding="utf-8",
            )
            typer.echo(
                f"trained best_acc={result.best_accuracy:.4f} "
                f"epoch={result.best_epoch} ckpt={result.best_checkpoint}"
            )
            typer.echo(f"wrote {output}")
        except Exception as exc:  # noqa: BLE001
            typer.echo(str(exc), err=True)
            raise typer.Exit(code=1) from exc

    @app.command("evaluate")
    def evaluate_cmd(
        checkpoint: Annotated[Path, typer.Option("--checkpoint", "-k")],
        config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
        samples: Annotated[int, typer.Option("--samples")] = 32,
    ) -> None:
        """Evaluate baseline RNN checkpoint on toy sequences."""
        reg = _registry(config)
        try:
            seqs, labels = toy_sequences(
                n=samples,
                d=reg.config.model.input_size,
                num_classes=reg.config.model.num_classes,
                seed=reg.config.seed + 1,
            )
            metrics = reg.evaluate(seqs, labels, checkpoint=checkpoint)
            typer.echo(json.dumps(metrics.to_dict(), indent=2, sort_keys=True))
        except Exception as exc:  # noqa: BLE001
            typer.echo(str(exc), err=True)
            raise typer.Exit(code=1) from exc

    @app.command("predict")
    def predict_cmd(
        checkpoint: Annotated[Path, typer.Option("--checkpoint", "-k")],
        config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
        samples: Annotated[int, typer.Option("--samples")] = 4,
    ) -> None:
        """Predict sign classes for toy TemporalSequences."""
        reg = _registry(config)
        try:
            seqs, _labels = toy_sequences(
                n=samples,
                d=reg.config.model.input_size,
                num_classes=reg.config.model.num_classes,
                seed=7,
            )
            preds = reg.predict(seqs, checkpoint=checkpoint)
            typer.echo(json.dumps(preds, indent=2, sort_keys=True))
        except Exception as exc:  # noqa: BLE001
            typer.echo(str(exc), err=True)
            raise typer.Exit(code=1) from exc

    @app.command("export")
    def export_cmd(
        checkpoint: Annotated[Path, typer.Option("--checkpoint", "-k")],
        output: Annotated[Path, typer.Option("--output", "-o")],
        backend: Annotated[
            str,
            typer.Option("--backend", "-b", help="pytorch|onnx|torchscript"),
        ] = "pytorch",
        config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
    ) -> None:
        """Export baseline RNN (PyTorch / ONNX interface / TorchScript interface)."""
        reg = _registry(config)
        try:
            path = reg.export(checkpoint, output, backend=ExportBackend(backend.lower()))
            typer.echo(f"exported {path} backend={backend}")
        except Exception as exc:  # noqa: BLE001
            typer.echo(str(exc), err=True)
            raise typer.Exit(code=1) from exc

    @app.command("model-info")
    def model_info_cmd(
        config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
    ) -> None:
        """Show baseline RNN platform info."""
        typer.echo(json.dumps(_registry(config).info(), indent=2, sort_keys=True))
