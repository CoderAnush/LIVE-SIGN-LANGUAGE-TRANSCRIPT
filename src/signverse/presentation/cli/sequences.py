"""CLI for temporal sequences (Phase 7)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.features.models.feature_metadata import FeatureMetadata
from signverse.features.models.feature_vector import FeatureVector
from signverse.features.models.frame_features import FrameFeatures
from signverse.sequences.config import SequenceConfig
from signverse.sequences.exporter import SequenceExporter
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.registry import SequenceRegistry
from signverse.sequences.types import ExportFormat, WindowMode
from signverse.sequences.validator import SequenceValidator

sequences_app = typer.Typer(
    name="sequences",
    help="Temporal sequences (Phase 7): FrameFeatures → TemporalSequence (no ML).",
    add_completion=False,
    no_args_is_help=True,
)


def _registry(config: Path | None = None) -> SequenceRegistry:
    if config is not None:
        return SequenceRegistry(SequenceConfig.from_yaml(config))
    return SequenceRegistry()


def _synthetic_frames(
    n: int = 40,
    dim: int = 8,
    *,
    video_id: str = "seq-demo",
) -> list[FrameFeatures]:
    frames: list[FrameFeatures] = []
    names = [f"f{i}" for i in range(dim)]
    for t in range(n):
        values = [float((t + 1) * (i + 1) % 17) / 17.0 for i in range(dim)]
        frames.append(
            FrameFeatures(
                vector=FeatureVector(names=names, values=values),
                metadata=FeatureMetadata(
                    frame_index=t,
                    video_id=video_id,
                    dimension=dim,
                ),
            )
        )
    return frames


def _load_frames(path: Path) -> list[FrameFeatures]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return [FrameFeatures.model_validate(item) for item in raw]
    if isinstance(raw, dict) and "frames" in raw:
        return [FrameFeatures.model_validate(item) for item in raw["frames"]]
    # Single frame — wrap
    return [FrameFeatures.model_validate(raw)]


@sequences_app.command("info")
def sequences_info(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Show sequence layer configuration and ownership."""
    typer.echo(json.dumps(_registry(config).info(), indent=2, sort_keys=True))


@sequences_app.command("build")
def sequences_build(
    output: Annotated[Path, typer.Option("--output", "-o")],
    frames: Annotated[
        Path | None,
        typer.Option("--frames", "-f", help="FrameFeatures JSON array or wrapper"),
    ] = None,
    synthetic: Annotated[bool, typer.Option("--synthetic/--no-synthetic")] = True,
    n_frames: Annotated[int, typer.Option("--n-frames")] = 40,
    window: Annotated[int | None, typer.Option("--window")] = None,
    stride: Annotated[int | None, typer.Option("--stride")] = None,
    mode: Annotated[str | None, typer.Option("--mode", help="fixed|variable|sliding")] = None,
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Build TemporalSequence list from FrameFeatures or synthetic stream."""
    registry = _registry(config)
    updates: dict[str, object] = {}
    if window is not None:
        updates["window_size"] = window
    if stride is not None:
        updates["stride"] = stride
    if mode is not None:
        updates["window_mode"] = WindowMode(mode)
    if updates:
        registry.config = registry.config.model_copy(update=updates)
        registry.builder = registry.builder.__class__(registry.config)
    try:
        if frames is not None:
            stream = _load_frames(frames)
        elif synthetic:
            stream = _synthetic_frames(n_frames)
        else:
            typer.echo("Provide --frames or --synthetic", err=True)
            raise typer.Exit(code=1)
        sequences = registry.build(stream)
        path = SequenceExporter().export_json(sequences, output)
        typer.echo(
            f"wrote {path} sequences={len(sequences)} "
            f"window={registry.config.window_mode} size={registry.config.window_size}"
        )
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@sequences_app.command("validate")
def sequences_validate(
    path: Annotated[Path, typer.Argument(help="TemporalSequence JSON (list or object)")],
) -> None:
    """Validate TemporalSequence JSON."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else [raw]
        report_issues = []
        status = "valid"
        for item in items:
            seq = TemporalSequence.model_validate(item)
            report = SequenceValidator().validate(seq)
            report_issues.extend(report.issues)
            if report.status.value == "invalid":
                status = "invalid"
            elif report.status.value == "warnings" and status == "valid":
                status = "warnings"
        payload = {
            "status": status,
            "count": len(items),
            "issues": [i.model_dump(mode="json") for i in report_issues],
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True))
        if status == "invalid":
            raise typer.Exit(code=1)
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@sequences_app.command("inspect")
def sequences_inspect(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
    n_frames: Annotated[int, typer.Option("--n-frames")] = 40,
) -> None:
    """Inspect synthetic temporal sequences."""
    registry = _registry(config)
    try:
        sequences = registry.build(_synthetic_frames(n_frames))
        batches = registry.batch(sequences)
        payload = {
            "sequence_count": len(sequences),
            "batch_count": len(batches),
            "sample_ids": [s.sequence_id for s in sequences[:5]],
            "true_lengths": [s.true_length for s in sequences[:5]],
            "padded_lengths": [s.length() for s in sequences[:5]],
            "feature_dim": sequences[0].feature_dim() if sequences else 0,
            "window_mode": registry.config.window_mode,
            "ml": False,
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@sequences_app.command("export")
def sequences_export(
    path: Annotated[Path, typer.Argument()],
    output: Annotated[Path, typer.Option("--output", "-o")],
    fmt: Annotated[str, typer.Option("--format", "-f")] = "json",
) -> None:
    """Export sequences to JSON/NumPy (parquet stub)."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        items = raw if isinstance(raw, list) else [raw]
        sequences = [TemporalSequence.model_validate(item) for item in items]
        out = SequenceExporter().export(sequences, output, fmt=ExportFormat(fmt.lower()))
        typer.echo(f"exported {out}")
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
