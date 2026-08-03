"""CLI commands for video infrastructure (Phase 3)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.annotations.registry import AnnotationRegistry
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.video.backends import SyntheticBackend
from signverse.video.exceptions import VideoError, VideoNotFoundError
from signverse.video.loader import VideoLoader
from signverse.video.metadata import MetadataExtractor
from signverse.video.registry import VideoRegistry
from signverse.video.sampler import FrameSampler
from signverse.video.types import SampleMode
from signverse.video.validator import VideoValidator

video_app = typer.Typer(
    name="video",
    help="Video infrastructure (Phase 3): list, inspect, validate, sample (no preprocessing).",
    add_completion=False,
    no_args_is_help=True,
)


def _registry() -> VideoRegistry:
    paths = DataPaths()
    datasets = DatasetRegistry(paths=paths)
    annotations = AnnotationRegistry(dataset_registry=datasets, paths=paths)
    return VideoRegistry(
        dataset_registry=datasets,
        annotation_registry=annotations,
        paths=paths,
    )


@video_app.command("list")
def video_list(
    dataset: Annotated[
        str | None,
        typer.Option("--dataset", "-d", help="Discover videos for a registered dataset id"),
    ] = None,
    discover: Annotated[
        bool,
        typer.Option("--discover/--no-discover", help="Scan dataset raw tree when listing"),
    ] = True,
) -> None:
    """List registered or discovered videos."""
    registry = _registry()
    if dataset and discover:
        found = registry.discover(dataset, register=True)
        if not found:
            typer.echo(f"No videos discovered for dataset={dataset}")
            raise typer.Exit(code=0)
    videos = registry.list_videos()
    if not videos:
        typer.echo("No videos registered. Use --dataset <id> or register via API.")
        raise typer.Exit(code=0)
    for video in videos:
        typer.echo(
            f"{video.video_id}\tdataset={video.dataset_id or '-'}\t"
            f"split={video.split or '-'}\tpath={video.path}"
        )


@video_app.command("info")
def video_info(
    video_id: Annotated[str, typer.Argument(help="Registered video id")],
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Register and use this path if not already registered"),
    ] = None,
) -> None:
    """Show registry entry and basic metadata."""
    registry = _registry()
    try:
        if path is not None:
            registry.register_path(path, video_id=video_id, probe=False)
        video = registry.get(video_id)
        try:
            meta = registry.metadata(video_id)
            meta_payload = meta.model_dump(mode="json")
        except Exception as exc:  # noqa: BLE001
            meta_payload = {"error": str(exc)}
        payload = {
            "video": video.model_dump(mode="json"),
            "metadata": meta_payload,
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except VideoNotFoundError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@video_app.command("validate")
def video_validate(
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Validate a single video path"),
    ] = None,
    video_id: Annotated[
        str | None,
        typer.Option("--id", help="Validate a registered video id"),
    ] = None,
    dataset: Annotated[
        str | None,
        typer.Option("--dataset", "-d", help="Discover+validate a dataset"),
    ] = None,
) -> None:
    """Validate video file structure / readability."""
    registry = _registry()
    validator = VideoValidator()
    exit_code = 0

    if path is not None:
        report = validator.validate_path(path, video_id=video_id)
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        if report.status.value == "invalid":
            raise typer.Exit(code=1)
        return

    if dataset is not None:
        videos = registry.discover(dataset, register=True)
        reports = validator.validate_many(videos)
        for report in reports:
            typer.echo(
                f"[{report.video_id}] status={report.status.value} "
                f"errors={report.error_count()} warnings={report.warning_count()}"
            )
            for issue in report.issues:
                typer.echo(f"  - {issue.severity.value}: {issue.code}: {issue.message}")
            if report.status.value == "invalid":
                exit_code = 1
        raise typer.Exit(code=exit_code)

    if video_id is not None:
        try:
            video = registry.get(video_id)
        except VideoNotFoundError as exc:
            typer.echo(str(exc), err=True)
            raise typer.Exit(code=1) from exc
        report = validator.validate_file(video)
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        if report.status.value == "invalid":
            raise typer.Exit(code=1)
        return

    typer.echo("Provide --path, --id, or --dataset", err=True)
    raise typer.Exit(code=1)


@video_app.command("metadata")
def video_metadata(
    path: Annotated[Path, typer.Argument(help="Path to a video file")],
    video_id: Annotated[
        str | None,
        typer.Option("--id", help="Override video id"),
    ] = None,
    synthetic_frames: Annotated[
        int | None,
        typer.Option(
            "--synthetic-frames",
            help="Use synthetic structure (for tests / hermetic demos)",
        ),
    ] = None,
) -> None:
    """Probe container metadata (no preprocessing)."""
    try:
        if synthetic_frames is not None:
            backend = SyntheticBackend(
                video_id=video_id or path.stem,
                frame_count=synthetic_frames,
                path=path,
            )
            backend.open(path)
            meta = backend.probe()
            backend.close()
        else:
            meta = MetadataExtractor().extract(path, video_id=video_id)
        typer.echo(json.dumps(meta.model_dump(mode="json"), indent=2, sort_keys=True))
    except VideoError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@video_app.command("inspect")
def video_inspect(
    path: Annotated[Path, typer.Argument(help="Path to a video file")],
    frames: Annotated[
        int,
        typer.Option("--frames", "-n", help="How many structural frames to inspect"),
    ] = 5,
    synthetic_frames: Annotated[
        int | None,
        typer.Option("--synthetic-frames", help="Use synthetic backend frame count"),
    ] = None,
) -> None:
    """Inspect structural frame indices near the start of the stream."""
    from signverse.video.reader import VideoReader

    backend = None
    if synthetic_frames is not None:
        backend = SyntheticBackend(
            video_id=path.stem,
            frame_count=synthetic_frames,
            path=path,
        )
    try:
        with VideoReader(path, backend=backend) as reader:
            meta = reader.metadata()
            collected = []
            for i, frame in enumerate(reader):
                if i >= frames:
                    break
                collected.append(frame.model_dump(mode="json"))
            payload = {
                "metadata": meta.model_dump(mode="json"),
                "frames": collected,
            }
            typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except VideoError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@video_app.command("sample")
def video_sample(
    path: Annotated[Path, typer.Argument(help="Path to a video file")],
    mode: Annotated[
        str,
        typer.Option("--mode", "-m", help="Sampling mode"),
    ] = SampleMode.EVERY_N.value,
    every_n: Annotated[int, typer.Option("--every-n")] = 2,
    target_fps: Annotated[float | None, typer.Option("--target-fps")] = None,
    max_samples: Annotated[int | None, typer.Option("--max")] = 10,
    seed: Annotated[int | None, typer.Option("--seed")] = 0,
    synthetic_frames: Annotated[
        int | None,
        typer.Option("--synthetic-frames", help="Use synthetic backend frame count"),
    ] = None,
) -> None:
    """Emit sampled frame indices (no resize / color conversion)."""
    from signverse.video.reader import VideoReader

    backend = None
    if synthetic_frames is not None:
        backend = SyntheticBackend(
            video_id=path.stem,
            frame_count=synthetic_frames,
            path=path,
        )
    try:
        with VideoReader(path, backend=backend) as reader:
            sampler = FrameSampler(
                reader,
                mode=mode,
                every_n=every_n,
                target_fps=target_fps,
                max_samples=max_samples,
                seed=seed,
            )
            payload = {
                "mode": mode,
                "indices": sampler.indices(),
                "references": [r.model_dump(mode="json") for r in sampler.references()],
            }
            typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except (VideoError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@video_app.command("open")
def video_open_check(
    video_id: Annotated[str, typer.Argument()],
    path: Annotated[Path, typer.Option("--path", "-p")],
) -> None:
    """Register a video and open a reader (smoke check)."""
    registry = _registry()
    registry.register_path(path, video_id=video_id, probe=False)
    loader = VideoLoader(registry)
    try:
        reader = loader.load(video_id)
        meta = reader.metadata()
        reader.close()
        typer.echo(json.dumps(meta.model_dump(mode="json"), indent=2, sort_keys=True))
    except VideoError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
