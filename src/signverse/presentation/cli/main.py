"""SignVerse AI command-line interface."""

from __future__ import annotations

import typer

from signverse import __version__
from signverse.application.config import ConfigurationManager
from signverse.infrastructure.logging import configure_logging, get_logger
from signverse.presentation.cli.annotations import annotations_app
from signverse.presentation.cli.datasets import datasets_app
from signverse.presentation.cli.features import features_app
from signverse.presentation.cli.geometry import geometry_app
from signverse.presentation.cli.perception import perception_app
from signverse.presentation.cli.sequences import sequences_app
from signverse.presentation.cli.train import register_train_commands
from signverse.presentation.cli.video import video_app

app = typer.Typer(
    name="signverse",
    help="SignVerse AI — Real-Time Continuous Sign Language Transcription Platform",
    add_completion=False,
    no_args_is_help=True,
)
app.add_typer(datasets_app, name="datasets")
app.add_typer(annotations_app, name="annotations")
app.add_typer(video_app, name="video")
app.add_typer(perception_app, name="perception")
app.add_typer(geometry_app, name="geometry")
app.add_typer(features_app, name="features")
app.add_typer(sequences_app, name="sequences")
register_train_commands(app)

@app.command("version")
def version() -> None:
    """Print package semantic version."""
    typer.echo(__version__)


@app.command("health")
def health(
    mode: str | None = typer.Option(
        None,
        "--mode",
        "-m",
        help="Optional config mode overlay (development|production).",
    ),
) -> None:
    """Load configuration and report foundation health."""
    config = ConfigurationManager()
    settings = config.settings(mode=mode)
    logger = configure_logging(
        level=settings.logging.level,
        logger_name=settings.logging.logger_name,
        json_logs=settings.logging.json_logs,
    )
    logger.info(
        "health_ok app=%s env=%s version=%s",
        settings.app.name,
        settings.app.environment,
        settings.app.version,
    )
    typer.echo("ok")
    typer.echo(f"app={settings.app.name}")
    typer.echo(f"environment={settings.app.environment}")
    typer.echo(f"version={__version__}")
    typer.echo(f"config_root={config.repo_root}")


@app.callback()
def main_callback() -> None:
    """SignVerse AI CLI."""
    get_logger()


def main() -> None:
    app()


if __name__ == "__main__":
    main()
