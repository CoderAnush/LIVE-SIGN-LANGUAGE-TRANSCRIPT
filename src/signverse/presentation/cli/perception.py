"""CLI commands for perception landmark extraction (Phase 4)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionError
from signverse.perception.exporter import LandmarkExporter
from signverse.perception.extractors.frame_extractor import FrameExtractor
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import ExportFormat, PerceptionBackendKind
from signverse.perception.validator import LandmarkValidator
from signverse.video.backends import SyntheticBackend
from signverse.video.reader import VideoReader

perception_app = typer.Typer(
    name="perception",
    help="Perception landmarks (Phase 4): extract / validate / export — no feature engineering.",
    add_completion=False,
    no_args_is_help=True,
)


def _registry(config_path: Path | None = None) -> PerceptionRegistry:
    if config_path is not None:
        return PerceptionRegistry(PerceptionConfig.from_yaml(config_path))
    return PerceptionRegistry()


@perception_app.command("info")
def perception_info(
    config: Annotated[
        Path | None,
        typer.Option("--config", "-c", help="Perception YAML config"),
    ] = None,
) -> None:
    """Show perception backends and active configuration."""
    registry = _registry(config)
    typer.echo(json.dumps(registry.info(), indent=2, sort_keys=True))


@perception_app.command("extract")
def perception_extract(
    output: Annotated[Path, typer.Option("--output", "-o", help="Canonical JSON output path")],
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Optional video path for frame index source"),
    ] = None,
    frames: Annotated[int, typer.Option("--frames", "-n", help="Number of frames")] = 5,
    backend: Annotated[
        str,
        typer.Option("--backend", "-b", help="synthetic | mediapipe_holistic | ..."),
    ] = "synthetic",
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
    width: Annotated[int, typer.Option("--width")] = 64,
    height: Annotated[int, typer.Option("--height")] = 64,
) -> None:
    """Extract canonical landmarks (defaults to synthetic backend without MediaPipe)."""
    registry = _registry(config)
    extractor = registry.create_extractor(backend)
    items: list[tuple[PerceptionFrame, object | None]] = []
    video_id = "synthetic"
    try:
        if path is not None and path.is_file():
            video_id = path.stem
            synth = SyntheticBackend(
                video_id=video_id,
                frame_count=frames,
                fps=30.0,
                width=width,
                height=height,
                path=path,
            )
            with VideoReader(path, video_id=video_id, backend=synth) as reader:
                bridge = FrameExtractor()
                for i, (frame, image) in enumerate(bridge.from_reader(reader)):
                    if i >= frames:
                        break
                    items.append((frame, image))
        else:
            for i in range(frames):
                items.append(
                    (
                        PerceptionFrame(
                            frame_index=i,
                            video_id=video_id,
                            width=width,
                            height=height,
                            timestamp_sec=i / 30.0,
                        ),
                        None,
                    )
                )
        with extractor:
            result = extractor.extract_video_result(items, video_id=video_id)
        out = LandmarkExporter().export_json(result, output)
        typer.echo(
            f"wrote {out} frames={len(result.frames)} backend={result.backend} "
            f"hands_missing={result.statistics.frames_missing_both_hands}"
        )
    except PerceptionError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@perception_app.command("validate")
def perception_validate(
    path: Annotated[Path, typer.Argument(help="Path to extraction JSON")],
) -> None:
    """Validate a canonical extraction JSON file."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        from signverse.perception.models.extraction_result import ExtractionResult

        result = ExtractionResult.model_validate(data)
        report = LandmarkValidator().validate_result(result)
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        if report.status.value == "invalid":
            raise typer.Exit(code=1)
    except PerceptionError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@perception_app.command("export")
def perception_export(
    path: Annotated[Path, typer.Argument(help="Canonical extraction JSON")],
    output: Annotated[Path, typer.Option("--output", "-o")],
    fmt: Annotated[str, typer.Option("--format", "-f", help="json | csv | parquet")] = "csv",
) -> None:
    """Export canonical landmarks to JSON/CSV (parquet stub)."""
    try:
        from signverse.perception.models.extraction_result import ExtractionResult

        result = ExtractionResult.model_validate(json.loads(path.read_text(encoding="utf-8")))
        out = LandmarkExporter().export(result, output, fmt=ExportFormat(fmt.lower()))
        typer.echo(f"exported {out}")
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@perception_app.command("inspect")
def perception_inspect(
    frames: Annotated[int, typer.Option("--frames", "-n")] = 1,
    backend: Annotated[str, typer.Option("--backend", "-b")] = "synthetic",
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Inspect a small synthetic extraction (debug)."""
    registry = _registry(config)
    try:
        extractor = registry.create_extractor(backend)
        items = [
            (
                PerceptionFrame(
                    frame_index=i,
                    video_id="inspect",
                    width=64,
                    height=64,
                    timestamp_sec=float(i) / 30.0,
                ),
                None,
            )
            for i in range(frames)
        ]
        with extractor:
            result = extractor.extract_video_result(items, video_id="inspect")
        first = result.frames[0] if result.frames else None
        payload = {
            "backend": result.backend,
            "statistics": result.statistics.model_dump(mode="json"),
            "sample_frame": first.model_dump(mode="json") if first else None,
            "requested_backend": PerceptionBackendKind(backend).value,
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True, default=str))
    except PerceptionError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
