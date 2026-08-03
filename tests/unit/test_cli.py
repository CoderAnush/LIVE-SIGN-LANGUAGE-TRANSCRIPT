"""CLI smoke tests."""

from __future__ import annotations

from typer.testing import CliRunner

from signverse.presentation.cli.main import app

runner = CliRunner()


def test_cli_version() -> None:
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert result.stdout.strip() == "0.7.0"


def test_cli_health() -> None:
    result = runner.invoke(app, ["health"])
    assert result.exit_code == 0
    assert "ok" in result.stdout
    assert "SignVerse AI" in result.stdout
