"""CLI for skeletal geometry (Phase 5)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.geometry.config import GeometryConfig
from signverse.geometry.exceptions import GeometryError
from signverse.geometry.exporter import GeometryExporter
from signverse.geometry.registry import GeometryRegistry
from signverse.geometry.types import ExportFormat
from signverse.geometry.validator import GeometryValidator
from signverse.perception.models.extraction_result import ExtractionResult
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import PerceptionBackendKind

geometry_app = typer.Typer(
    name="geometry",
    help="Skeletal geometry (Phase 5): compute / validate / export — no ML features.",
    add_completion=False,
    no_args_is_help=True,
)


def _registry(config: Path | None = None) -> GeometryRegistry:
    if config is not None:
        return GeometryRegistry(GeometryConfig.from_yaml(config))
    return GeometryRegistry()


@geometry_app.command("info")
def geometry_info(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Show geometry engine configuration and ownership."""
    typer.echo(json.dumps(_registry(config).info(), indent=2, sort_keys=True))


@geometry_app.command("compute")
def geometry_compute(
    output: Annotated[Path, typer.Option("--output", "-o")],
    landmarks: Annotated[
        Path | None,
        typer.Option("--landmarks", "-l", help="Perception extraction JSON"),
    ] = None,
    frame_index: Annotated[int, typer.Option("--frame", "-f")] = 0,
    synthetic: Annotated[
        bool,
        typer.Option("--synthetic/--no-synthetic", help="Use synthetic holistic landmarks"),
    ] = True,
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Compute SkeletonGeometry from landmarks or synthetic perception."""
    registry = _registry(config)
    try:
        if landmarks is not None:
            data = json.loads(landmarks.read_text(encoding="utf-8"))
            if "frames" in data:
                result = ExtractionResult.model_validate(data)
                if not result.frames:
                    raise GeometryError("extraction JSON has no frames")
                idx = min(frame_index, len(result.frames) - 1)
                holistic = result.frames[idx].landmarks
            else:
                holistic = HolisticLandmarks.model_validate(data)
        elif synthetic:
            from signverse.perception.models.frame_result import PerceptionFrame

            perc = PerceptionRegistry()
            extractor = perc.create_extractor(PerceptionBackendKind.SYNTHETIC)
            with extractor:
                fl = extractor.extract_frame(
                    PerceptionFrame(frame_index=0, video_id="geom", width=64, height=64)
                )
            holistic = fl.landmarks
        else:
            typer.echo("Provide --landmarks or --synthetic", err=True)
            raise typer.Exit(code=1)
        geom = registry.compute(holistic)
        path = GeometryExporter().export_json(geom, output)
        typer.echo(
            f"wrote {path} angles={geom.statistics.joint_angle_count} "
            f"bones={geom.statistics.bone_vector_count} "
            f"completeness={geom.statistics.completeness_ratio}"
        )
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@geometry_app.command("validate")
def geometry_validate(
    path: Annotated[Path, typer.Argument(help="SkeletonGeometry JSON")],
) -> None:
    """Validate a geometry JSON document."""
    try:
        from signverse.geometry.models.geometry import SkeletonGeometry

        skeleton = SkeletonGeometry.model_validate(
            json.loads(path.read_text(encoding="utf-8"))
        )
        report = GeometryValidator().validate(skeleton)
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        if report.status.value == "invalid":
            raise typer.Exit(code=1)
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@geometry_app.command("export")
def geometry_export(
    path: Annotated[Path, typer.Argument()],
    output: Annotated[Path, typer.Option("--output", "-o")],
    fmt: Annotated[str, typer.Option("--format", "-f")] = "csv",
) -> None:
    """Export SkeletonGeometry to JSON/CSV (parquet stub)."""
    try:
        from signverse.geometry.models.geometry import SkeletonGeometry

        skeleton = SkeletonGeometry.model_validate(
            json.loads(path.read_text(encoding="utf-8"))
        )
        out = GeometryExporter().export(skeleton, output, fmt=ExportFormat(fmt.lower()))
        typer.echo(f"exported {out}")
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@geometry_app.command("inspect")
def geometry_inspect(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Inspect geometry on one synthetic holistic frame."""
    from signverse.perception.models.frame_result import PerceptionFrame

    registry = _registry(config)
    perc = PerceptionRegistry()
    extractor = perc.create_extractor(PerceptionBackendKind.SYNTHETIC)
    try:
        with extractor:
            fl = extractor.extract_frame(
                PerceptionFrame(frame_index=0, video_id="inspect", width=64, height=64)
            )
        geom = registry.compute(fl.landmarks)
        payload = {
            "statistics": geom.statistics.model_dump(mode="json"),
            "symmetry_score": geom.symmetry_score,
            "left_hand_angles": len(geom.left_hand.angles),
            "right_hand_angles": len(geom.right_hand.angles),
            "pose_angles": len(geom.pose.angles),
            "normalized": geom.normalized,
            "sample_left_spread": geom.left_hand.spread.model_dump(mode="json")
            if geom.left_hand.spread
            else None,
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
