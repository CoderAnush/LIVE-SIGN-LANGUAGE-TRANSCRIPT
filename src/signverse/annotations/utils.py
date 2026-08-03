"""Shared utilities for annotation adapters (no media decoding)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def optional_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def optional_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def first_existing(root: Path, candidates: list[str]) -> Path | None:
    for rel in candidates:
        candidate = root / rel
        if candidate.is_file():
            return candidate
    return None


def list_files(root: Path, patterns: tuple[str, ...]) -> list[Path]:
    found: list[Path] = []
    if not root.is_dir():
        return found
    for pattern in patterns:
        found.extend(sorted(root.rglob(pattern)))
    # de-dupe preserving order
    seen: set[Path] = set()
    unique: list[Path] = []
    for path in found:
        resolved = path.resolve()
        if resolved not in seen and path.is_file():
            seen.add(resolved)
            unique.append(path)
    return unique
