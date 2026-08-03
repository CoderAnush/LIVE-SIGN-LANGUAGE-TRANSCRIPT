"""Video metadata probing."""

from __future__ import annotations

from pathlib import Path

from signverse.video.backends import VideoBackend, select_backend
from signverse.video.models import VideoMetadata, VideoStatistics
from signverse.video.utils import ensure_path


class MetadataExtractor:
    """Extract canonical container metadata without preprocessing."""

    def __init__(self, *, prefer_pyav: bool = True) -> None:
        self.prefer_pyav = prefer_pyav

    def extract(
        self,
        path: Path | str,
        *,
        video_id: str | None = None,
        backend: VideoBackend | None = None,
    ) -> VideoMetadata:
        resolved = ensure_path(path)
        owned = backend is None
        active = backend or select_backend(
            resolved,
            prefer_pyav=self.prefer_pyav,
            video_id=video_id,
        )
        try:
            if not active.is_open():
                active.open(resolved)
            meta = active.probe()
            if video_id:
                meta = meta.model_copy(update={"video_id": video_id})
            return meta
        finally:
            if owned and active.is_open():
                active.close()

    def statistics(self, metadata: VideoMetadata) -> VideoStatistics:
        resolution = None
        if metadata.width and metadata.height:
            resolution = f"{metadata.width}x{metadata.height}"
        return VideoStatistics(
            video_id=metadata.video_id,
            frame_count=metadata.frame_count,
            duration_sec=metadata.duration_sec,
            fps=metadata.fps,
            size_bytes=metadata.size_bytes,
            resolution=resolution,
            attributes={"backend": metadata.backend},
        )
