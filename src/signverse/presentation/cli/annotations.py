"""CLI commands for canonical annotation management (Phase 2)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from signverse.annotations.exceptions import (
    AnnotationError,
    AnnotationNotFoundError,
)
from signverse.annotations.exporter import AnnotationExporter, ExportFormat
from signverse.annotations.registry import AnnotationRegistry
from signverse.annotations.schema import ANNOTATION_SCHEMA_VERSION
from signverse.annotations.validator import AnnotationValidator
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry

annotations_app = typer.Typer(
    name="annotations",
    help="Canonical annotation layer (Phase 2): load, validate, convert, export.",
    add_completion=False,
    no_args_is_help=True,
)


def _ann_registry() -> AnnotationRegistry:
    data_paths = DataPaths()
    return AnnotationRegistry(dataset_registry=DatasetRegistry(paths=data_paths), paths=data_paths)


@annotations_app.command("list")
def annotations_list() -> None:
    """List registered annotation adapters."""
    registry = _ann_registry()
    for info in registry.list_info():
        langs = ",".join(str(x) for x in info.get("languages", [])) or "-"
        typer.echo(
            f"{info['dataset_id']}\t{info['display_name']}\t"
            f"v{info['dataset_version']}\t{info['adapter_class']}\tlanguages={langs}"
        )


@annotations_app.command("info")
def annotations_info(
    dataset: Annotated[str, typer.Argument(help="Dataset id, e.g. wlasl")],
) -> None:
    """Show adapter + schema metadata for a dataset."""
    registry = _ann_registry()
    try:
        info = registry.describe(dataset)
    except AnnotationNotFoundError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    info["annotation_schema_version"] = ANNOTATION_SCHEMA_VERSION
    try:
        raw_root = registry.resolve_raw_root(dataset)
        info["raw_root"] = str(raw_root)
        adapter = registry.get_adapter(dataset)
        info["default_paths"] = [str(p) for p in adapter.default_annotation_paths(raw_root)]
    except Exception as exc:  # noqa: BLE001 — CLI should remain informative
        info["raw_root_error"] = str(exc)
    typer.echo(json.dumps(info, indent=2, sort_keys=True))


@annotations_app.command("validate")
def annotations_validate(
    dataset: Annotated[
        str | None,
        typer.Option("--dataset", "-d", help="Dataset id; default: all registered adapters"),
    ] = None,
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Explicit native annotation file or directory"),
    ] = None,
) -> None:
    """Validate loaded annotations as a canonical bundle."""
    registry = _ann_registry()
    validator = AnnotationValidator()
    targets = [dataset] if dataset else registry.list_ids()
    exit_code = 0
    for dataset_id in targets:
        try:
            if path is not None and dataset is not None:
                bundle = registry.load_from_path(dataset_id, path)
            else:
                bundle = registry.load(dataset_id, annotation_path=path)
            report = validator.validate(bundle)
        except AnnotationError as exc:
            typer.echo(f"[{dataset_id}] error={exc}", err=True)
            exit_code = 1
            continue
        except Exception as exc:  # adapter may raise generic IO errors
            typer.echo(f"[{dataset_id}] error={exc}", err=True)
            exit_code = 1
            continue
        typer.echo(
            f"[{dataset_id}] status={report.status.value} "
            f"videos={report.video_count} errors={report.error_count()} "
            f"warnings={report.warning_count()}"
        )
        for issue in report.issues:
            loc = f" @{issue.location}" if issue.location else ""
            typer.echo(f"  - {issue.severity.value}: {issue.code}: {issue.message}{loc}")
        if report.status.value == "invalid":
            exit_code = 1
    raise typer.Exit(code=exit_code)


@annotations_app.command("convert")
def annotations_convert(
    dataset: Annotated[str, typer.Argument(help="Dataset adapter id")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Canonical JSON output path")],
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Native annotation file (optional)"),
    ] = None,
) -> None:
    """Convert native annotations to canonical JSON."""
    registry = _ann_registry()
    exporter = AnnotationExporter()
    try:
        if path is not None:
            bundle = registry.load_from_path(dataset, path)
        else:
            bundle = registry.load(dataset)
        out = exporter.export_json(bundle, output)
    except AnnotationError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"wrote {out} videos={len(bundle.videos)} schema={ANNOTATION_SCHEMA_VERSION}")


@annotations_app.command("export")
def annotations_export(
    dataset: Annotated[str, typer.Argument(help="Dataset adapter id")],
    output: Annotated[Path, typer.Option("--output", "-o", help="Export destination path")],
    fmt: Annotated[
        str,
        typer.Option("--format", "-f", help="json | csv | parquet (parquet is stub)"),
    ] = "json",
    path: Annotated[
        Path | None,
        typer.Option("--path", "-p", help="Native annotation file (optional)"),
    ] = None,
) -> None:
    """Export canonical annotations to JSON, CSV, or Parquet interface."""
    registry = _ann_registry()
    exporter = AnnotationExporter()
    try:
        export_fmt = ExportFormat(fmt.lower())
    except ValueError as exc:
        typer.echo(f"Unsupported format '{fmt}'; use json, csv, or parquet", err=True)
        raise typer.Exit(code=1) from exc
    try:
        bundle = (
            registry.load_from_path(dataset, path)
            if path is not None
            else registry.load(dataset)
        )
        out = exporter.export(bundle, output, fmt=export_fmt)
    except AnnotationError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"exported format={fmt} path={out} videos={len(bundle.videos)}")
