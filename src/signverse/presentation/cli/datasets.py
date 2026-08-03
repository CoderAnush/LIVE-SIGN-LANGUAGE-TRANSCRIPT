"""CLI commands for dataset management (Phase 1)."""

from __future__ import annotations

import json
from typing import Annotated

import typer

from signverse.data.discovery import DatasetDiscovery
from signverse.data.download import DatasetDownloadManager
from signverse.data.errors import DatasetError, DatasetNotFoundError
from signverse.data.license_manager import LicenseManager
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.validator import DatasetValidator

datasets_app = typer.Typer(
    name="datasets",
    help="Dataset registry, validation, manifests, and download framework (Phase 1).",
    add_completion=False,
    no_args_is_help=True,
)


def _registry() -> DatasetRegistry:
    return DatasetRegistry(paths=DataPaths())


@datasets_app.command("list")
def datasets_list() -> None:
    """List registered datasets from configuration."""
    registry = _registry()
    ids = registry.list_ids()
    if not ids:
        typer.echo("No datasets registered under configs/datasets/")
        raise typer.Exit(code=0)
    for dataset_id in ids:
        cfg = registry.get_config(dataset_id)
        raw = registry.locate(dataset_id)
        has_dir = raw.is_dir()
        payload = False
        if has_dir:
            payload = any(
                p.is_file() and p.name not in {"README.md", ".gitkeep"}
                for p in raw.rglob("*")
            )
        marker = "payload" if payload else ("scaffold" if has_dir else "missing")
        typer.echo(
            f"{dataset_id}\t{cfg.dataset.name}\t{cfg.dataset.tier.value}\t"
            f"v{cfg.dataset.version}\traw={marker}"
        )


@datasets_app.command("info")
def datasets_info(
    dataset: Annotated[str, typer.Argument(help="Dataset id, e.g. wlasl")],
) -> None:
    """Show dataset metadata summary for consumers."""
    registry = _registry()
    try:
        summary = registry.metadata_summary(dataset)
    except DatasetNotFoundError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    licenses = LicenseManager(registry=registry).summary(dataset)
    summary["license_management"] = licenses
    typer.echo(json.dumps(summary, indent=2, sort_keys=True))


@datasets_app.command("validate")
def datasets_validate(
    dataset: Annotated[
        str | None,
        typer.Option("--dataset", "-d", help="Dataset id; default: all registered"),
    ] = None,
    write_manifest: Annotated[
        bool,
        typer.Option("--write-manifest", help="Persist manifest.json after validation"),
    ] = False,
) -> None:
    """Validate dataset structure (no preprocessing)."""
    registry = _registry()
    validator = DatasetValidator(registry=registry)
    targets = [dataset] if dataset else registry.list_ids()
    if not targets:
        typer.echo("No datasets to validate")
        raise typer.Exit(code=0)

    exit_code = 0
    for dataset_id in targets:
        try:
            report = validator.validate(dataset_id)
        except DatasetNotFoundError as exc:
            typer.echo(str(exc), err=True)
            exit_code = 1
            continue
        typer.echo(f"[{dataset_id}] status={report.status.value} errors={report.error_count()}")
        for issue in report.issues:
            typer.echo(f"  - {issue.severity}: {issue.code}: {issue.message}")
        if write_manifest:
            registry.write_manifest(dataset_id, report=report)
            typer.echo(f"  manifest written: {registry.paths.manifest_path(dataset_id)}")
        if report.status.value == "invalid":
            exit_code = 1
    raise typer.Exit(code=exit_code)


@datasets_app.command("manifest")
def datasets_manifest(
    dataset: Annotated[str, typer.Argument(help="Dataset id")],
    write: Annotated[
        bool,
        typer.Option("--write/--no-write", help="Write manifest.json to data/manifests"),
    ] = True,
) -> None:
    """Build (and optionally write) a dataset manifest."""
    registry = _registry()
    validator = DatasetValidator(registry=registry)
    try:
        report = validator.validate(dataset)
        manifest = registry.build_manifest(dataset, report=report)
        if write:
            path = registry.save_manifest(manifest)
            typer.echo(f"wrote {path}")
        typer.echo(json.dumps(manifest.to_public_dict(), indent=2, sort_keys=True))
    except DatasetError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


@datasets_app.command("status")
def datasets_status() -> None:
    """Discover local datasets and report validation / config status."""
    discovery = DatasetDiscovery(registry=_registry())
    rows = discovery.discover()
    if not rows:
        typer.echo("No datasets discovered")
        raise typer.Exit(code=0)
    for row in rows:
        typer.echo(
            f"{row.dataset_id}\tconfig={row.config_found}\t"
            f"payload={row.has_raw_content}\tstatus={row.validation_status.value}\t"
            f"dir={row.directory}"
        )


@datasets_app.command("download")
def datasets_download(
    dataset: Annotated[str, typer.Argument(help="Dataset id")],
    url: Annotated[
        str | None,
        typer.Option("--url", help="Override download URL (optional)"),
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Redownload even if file exists")] = False,
) -> None:
    """Explicitly download a dataset archive (framework only; never automatic)."""
    manager = DatasetDownloadManager(registry=_registry())
    try:

        def _progress(written: int, total: int | None) -> None:
            if total:
                pct = 100.0 * written / total
                typer.echo(f"\r{written}/{total} bytes ({pct:.1f}%)", nl=False)
            else:
                typer.echo(f"\r{written} bytes", nl=False)

        result = manager.download(dataset, url=url, force=force, progress=_progress)
        typer.echo("")
        typer.echo(
            json.dumps(
                {
                    "dataset_id": result.dataset_id,
                    "url": result.url,
                    "destination": str(result.destination),
                    "bytes_written": result.bytes_written,
                    "resumed": result.resumed,
                    "sha256": result.sha256,
                    "checksum_ok": result.checksum_ok,
                    "attempts": result.attempts,
                },
                indent=2,
            )
        )
    except DatasetError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
