"""Video infrastructure constants."""

from __future__ import annotations

VIDEO_SCHEMA_VERSION = "1.0.0"

DEFAULT_VIDEO_EXTENSIONS: tuple[str, ...] = (
    ".mp4",
    ".avi",
    ".mov",
    ".mkv",
    ".webm",
    ".m4v",
    ".mpg",
    ".mpeg",
    ".wmv",
)

# Soft default when container lacks FPS (never invent for official inventory).
PROBE_FALLBACK_FPS: float | None = None

DEFAULT_CACHE_CAPACITY = 128
DEFAULT_READER_CACHE_CAPACITY = 16
