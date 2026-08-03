"""Configuration models and loader (PHASE-0)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

from signverse.domain.common import ConfigurationError


class AppSettings(BaseModel):
    name: str = "SignVerse AI"
    version: str = "0.7.0"
    environment: str = "development"


class LoggingSettings(BaseModel):
    level: str = "INFO"
    json_logs: bool = False
    logger_name: str = "signverse"


class SessionSettings(BaseModel):
    default_privacy_mode: str = "ephemeral"
    default_language_pack: str = "stub-en-asl"


class RealtimeSettings(BaseModel):
    max_frame_queue: int = 64
    partial_emit_interval_ms: int = 200


class ApiSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


class PathSettings(BaseModel):
    data_dir: str = "data"
    models_dir: str = "models"
    artifacts_dir: str = "artifacts"


class SignVerseSettings(BaseModel):
    app: AppSettings = Field(default_factory=AppSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    session: SessionSettings = Field(default_factory=SessionSettings)
    realtime: RealtimeSettings = Field(default_factory=RealtimeSettings)
    api: ApiSettings = Field(default_factory=ApiSettings)
    paths: PathSettings = Field(default_factory=PathSettings)


def _deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in overlay.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ConfigurationError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ConfigurationError(f"Config root must be a mapping: {path}")
    return data


def resolve_repo_root(start: Path | None = None) -> Path:
    """Walk parents until configs/default.yaml is found."""
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "configs" / "default.yaml").is_file():
            return candidate
    raise ConfigurationError(
        "Could not locate repository root (missing configs/default.yaml). "
        "Run from the SignVerse checkout or set explicit config paths."
    )


class ConfigurationManager:
    """YAML-backed configuration manager implementing IConfigurationManager."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self._repo_root = repo_root or resolve_repo_root()
        self._config: dict[str, Any] = {}
        self._settings: SignVerseSettings | None = None

    @property
    def repo_root(self) -> Path:
        return self._repo_root

    def load(self, *, mode: str | None = None) -> dict[str, Any]:
        base = _read_yaml(self._repo_root / "configs" / "default.yaml")
        merged = base
        if mode:
            mode_path = self._repo_root / "configs" / "modes" / f"{mode}.yaml"
            if mode_path.is_file():
                merged = _deep_merge(base, _read_yaml(mode_path))
        self._config = merged
        self._settings = SignVerseSettings.model_validate(merged)
        return dict(self._config)

    def settings(self, *, mode: str | None = None) -> SignVerseSettings:
        if self._settings is None or mode is not None:
            self.load(mode=mode)
        assert self._settings is not None
        return self._settings

    def get(self, dotted_key: str, default: Any = None) -> Any:
        if not self._config:
            self.load()
        node: Any = self._config
        for part in dotted_key.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node
