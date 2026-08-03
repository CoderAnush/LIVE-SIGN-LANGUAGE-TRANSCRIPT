"""Sequence utilities."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from signverse.application.config import resolve_repo_root
from signverse.sequences.exceptions import SequenceConfigError


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def default_config_path(repo_root: Path | None = None) -> Path:
    root = repo_root or resolve_repo_root()
    return root / "configs" / "sequences" / "default.yaml"


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise SequenceConfigError(f"Sequence config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise SequenceConfigError(f"Sequence config root must be a mapping: {path}")
    return data


def make_sequence_id(
    video_id: str | None,
    start_index: int,
    end_index: int,
    *,
    ordinal: int = 0,
) -> str:
    vid = video_id or "unknown"
    return f"{vid}:win{ordinal}:{start_index}-{end_index}"
