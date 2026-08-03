"""Feature utilities (stdlib math — no geometry re-derivation)."""

from __future__ import annotations

import math
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from signverse.application.config import resolve_repo_root
from signverse.features.exceptions import FeatureConfigError


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def default_config_path(repo_root: Path | None = None) -> Path:
    root = repo_root or resolve_repo_root()
    return root / "configs" / "features" / "default.yaml"


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FeatureConfigError(f"Feature config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise FeatureConfigError(f"Feature config root must be a mapping: {path}")
    return data


def safe_float(value: float | int | bool | None, *, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    try:
        f = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(f):
        return default
    return f


def is_finite(value: float) -> bool:
    return math.isfinite(value)
