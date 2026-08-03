"""High-level video loader through the registry boundary."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from signverse.video.backends import SyntheticBackend
from signverse.video.exceptions import VideoNotFoundError
from signverse.video.models import VideoFile, VideoMetadata
from signverse.video.reader import VideoReader

if TYPE_CHECKING:
    from signverse.video.registry import VideoRegistry


class VideoLoader:
    """Open :class:`VideoReader` instances without exposing ad-hoc filesystem access."""

    def __init__(
        self,
        registry: VideoRegistry,
        *,
        prefer_pyav: bool = True,
    ) -> None:
        self.registry = registry
        self.prefer_pyav = prefer_pyav

    def load(self, video_id: str) -> VideoReader:
        video = self.registry.get(video_id)
        backend = self.registry.backend_for(video_id)
        reader = VideoReader(
            video.path,
            video_id=video.video_id,
            backend=backend,
            prefer_pyav=self.prefer_pyav,
        )
        return reader.open()

    def load_file(self, video: VideoFile) -> VideoReader:
        return VideoReader(
            video.path,
            video_id=video.video_id,
            prefer_pyav=self.prefer_pyav,
        ).open()

    def load_path(
        self,
        path: Path | str,
        *,
        video_id: str | None = None,
        synthetic: SyntheticBackend | None = None,
    ) -> VideoReader:
        """Open a concrete path after explicit registration path (escape hatch for CLI)."""
        return VideoReader(
            path,
            video_id=video_id,
            backend=synthetic,
            prefer_pyav=self.prefer_pyav,
        ).open()

    def metadata(self, video_id: str) -> VideoMetadata:
        return self.registry.metadata(video_id)

    def require(self, video_id: str) -> VideoFile:
        try:
            return self.registry.get(video_id)
        except VideoNotFoundError:
            raise
