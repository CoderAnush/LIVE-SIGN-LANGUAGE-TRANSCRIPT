"""Configuration manager tests."""

from __future__ import annotations

from pathlib import Path

from signverse.application.config import ConfigurationManager


def test_load_default_config() -> None:
    mgr = ConfigurationManager(repo_root=Path(__file__).resolve().parents[2])
    data = mgr.load()
    assert data["app"]["name"] == "SignVerse AI"
    settings = mgr.settings()
    assert settings.api.port == 8000
    assert settings.session.default_privacy_mode == "ephemeral"
    assert mgr.get("api.port") == 8000
    assert mgr.get("missing.key", "fallback") == "fallback"


def test_mode_overlay_development() -> None:
    mgr = ConfigurationManager(repo_root=Path(__file__).resolve().parents[2])
    settings = mgr.settings(mode="development")
    assert settings.app.environment == "development"
    assert settings.logging.level == "DEBUG"
