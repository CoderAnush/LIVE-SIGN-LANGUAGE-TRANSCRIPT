"""CLI for feature engineering (Phase 6)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.features.config import FeatureConfig
from signverse.features.exporter import FeatureExporter
from signverse.features.registry import FeatureRegistry
from signverse.features.types import ExportFormat, NormalizationMethod
from signverse.features.validator import FeatureValidator
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.registry import GeometryRegistry
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import PerceptionBackendKind

features_app = typer.Typer(
    name="features",
    help="Feature engineering (Phase 6): SkeletonGeometry → FrameFeatures (no sequences).",
    add_completion=False,
    no_args_is_help=True,
)


def _registry(config: Path | None = None) -> FeatureRegistry:
    if config is not None:
        return FeatureRegistry(FeatureConfig.from_yaml(config))
    return FeatureRegistry()


def _synthetic_geometry() -> SkeletonGeometry:
    perc = PerceptionRegistry()
    extractor = perc.create_extractor(PerceptionBackendKind.SYNTHETIC)
    with extractor:
        fl = extractor.extract_frame(
            PerceptionFrame(frame_index=0, video_id="feat", width=64, height=64)
        )
    return GeometryRegistry().compute(fl.landmarks)


@features_app.command("info")
def features_info(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Show feature engineering configuration and ownership."""
    typer.echo(json.dumps(_registry(config).info(), indent=2, sort_keys=True))


@features_app.command("compute")
def features_compute(
    output: Annotated[Path, typer.Option("--output", "-o")],
    geometry: Annotated[
        Path | None,
        typer.Option("--geometry", "-g", help="SkeletonGeometry JSON"),
    ] = None,
    synthetic: Annotated[bool, typer.Option("--synthetic/--no-synthetic")] = True,
    normalization: Annotated[
        str | None,
        typer.Option("--norm", help="none|minmax|zscore|scale|length"),
    ] = None,
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Compute FrameFeatures from geometry JSON or synthetic pipeline."""
    registry = _registry(config)
    try:
        if normalization is not None:
            registry.config = registry.config.model_copy(
                update={"normalization": NormalizationMethod(normalization)}
            )
            registry.engine = registry.engine.__class__(registry.config)
        if geometry is not None:
            skel = SkeletonGeometry.model_validate(
                json.loads(geometry.read_text(encoding="utf-8"))
            )
        elif synthetic:
            skel = _synthetic_geometry()
        else:
            typer.echo("Provide --geometry or --synthetic", err=True)
            raise typer.Exit(code=1)
        features = registry.compute(skel)
        path = FeatureExporter().export_json(features, output)
        typer.echo(
            f"wrote {path} dim={features.vector.dimension()} "
            f"mean={features.statistics.mean} norm={features.metadata.normalization}"
        )
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@features_app.command("validate")
def features_validate(
    path: Annotated[Path, typer.Argument(help="FrameFeatures JSON")],
) -> None:
    """Validate FrameFeatures JSON."""
    try:
        from signverse.features.models.frame_features import FrameFeatures

        features = FrameFeatures.model_validate(json.loads(path.read_text(encoding="utf-8")))
        report = FeatureValidator().validate(features)
        typer.echo(json.dumps(report.to_dict(), indent=2, sort_keys=True))
        if report.status.value == "invalid":
            raise typer.Exit(code=1)
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@features_app.command("export")
def features_export(
    path: Annotated[Path, typer.Argument()],
    output: Annotated[Path, typer.Option("--output", "-o")],
    fmt: Annotated[str, typer.Option("--format", "-f")] = "csv",
) -> None:
    """Export FrameFeatures to JSON/CSV/NumPy (parquet stub)."""
    try:
        from signverse.features.models.frame_features import FrameFeatures

        features = FrameFeatures.model_validate(json.loads(path.read_text(encoding="utf-8")))
        out = FeatureExporter().export(features, output, fmt=ExportFormat(fmt.lower()))
        typer.echo(f"exported {out}")
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@features_app.command("inspect")
def features_inspect(
    config: Annotated[Path | None, typer.Option("--config", "-c")] = None,
) -> None:
    """Inspect synthetic frame features."""
    registry = _registry(config)
    try:
        features = registry.compute(_synthetic_geometry())
        payload = {
            "dimension": features.vector.dimension(),
            "statistics": features.statistics.model_dump(mode="json"),
            "groups": {k: len(v) for k, v in features.groups.items()},
            "sample_names": features.vector.names[:12],
            "sample_values": features.vector.values[:12],
            "normalization": features.metadata.normalization,
            "temporal": False,
        }
        typer.echo(json.dumps(payload, indent=2, sort_keys=True))
    except Exception as exc:  # noqa: BLE001
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
