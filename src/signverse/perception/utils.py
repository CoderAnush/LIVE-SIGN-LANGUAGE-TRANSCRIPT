"""Shared perception utilities (no feature engineering)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from signverse.application.config import resolve_repo_root
from signverse.perception.exceptions import PerceptionConfigError


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def clamp01(value: float | None) -> float | None:
    if value is None:
        return None
    return max(0.0, min(1.0, float(value)))


def optional_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise PerceptionConfigError(f"Perception config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise PerceptionConfigError(f"Perception config root must be a mapping: {path}")
    return data


def default_config_path(repo_root: Path | None = None) -> Path:
    root = repo_root or resolve_repo_root()
    return root / "configs" / "perception" / "default.yaml"
