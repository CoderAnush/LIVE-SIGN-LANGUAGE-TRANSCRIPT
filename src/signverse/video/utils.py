"""Utilities for video infrastructure (paths, hashing, times). No media decode."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from signverse.video.constants import DEFAULT_VIDEO_EXTENSIONS


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def is_video_file(path: Path, *, extensions: Iterable[str] | None = None) -> bool:
    if not path.is_file():
        return False
    exts = tuple(extensions) if extensions is not None else DEFAULT_VIDEO_EXTENSIONS
    return path.suffix.lower() in {e.lower() for e in exts}


def file_size(path: Path) -> int:
    return path.stat().st_size


def file_mtime(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)


def file_ctime(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_ctime, tz=UTC)


def compute_checksum(
    path: Path,
    *,
    algorithm: str = "sha256",
    chunk_size: int = 1024 * 1024,
    max_bytes: int | None = None,
) -> str:
    """Compute file checksum. Optional max_bytes for partial (fast) probes."""
    digest = hashlib.new(algorithm)
    remaining = max_bytes
    with path.open("rb") as handle:
        while True:
            if remaining is not None and remaining <= 0:
                break
            to_read = chunk_size if remaining is None else min(chunk_size, remaining)
            chunk = handle.read(to_read)
            if not chunk:
                break
            digest.update(chunk)
            if remaining is not None:
                remaining -= len(chunk)
    return digest.hexdigest()


def aspect_ratio(width: int | None, height: int | None) -> float | None:
    if width is None or height is None or width <= 0 or height <= 0:
        return None
    return float(width) / float(height)


def timestamp_for_index(frame_index: int, fps: float | None) -> float | None:
    if fps is None or fps <= 0:
        return None
    return float(frame_index) / float(fps)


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
