"""VideoReader — open, probe, sequential/random access, seek, cleanup."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from types import TracebackType
from typing import Self

from signverse.video.backends import VideoBackend, select_backend
from signverse.video.exceptions import VideoOpenError, VideoReadError
from signverse.video.models import FrameBatch, FrameInfo, FrameRange, VideoMetadata
from signverse.video.utils import ensure_path


class VideoReader:
    """Infrastructure video reader (context-manager friendly).

    Does not preprocess, normalize, augment, or convert colors.
    """

    def __init__(
        self,
        path: Path | str | None = None,
        *,
        video_id: str | None = None,
        backend: VideoBackend | None = None,
        prefer_pyav: bool = True,
    ) -> None:
        self._path = ensure_path(path) if path is not None else None
        self._video_id = video_id
        self._prefer_pyav = prefer_pyav
        self._backend = backend
        self._owned_backend = backend is None
        self._metadata: VideoMetadata | None = None
        self._closed = True

    @property
    def path(self) -> Path | None:
        return self._path

    @property
    def video_id(self) -> str | None:
        return self._video_id or (self._metadata.video_id if self._metadata else None)

    @property
    def is_open(self) -> bool:
        return not self._closed and self._backend is not None and self._backend.is_open()

    def open(self, path: Path | str | None = None) -> Self:
        if path is not None:
            self._path = ensure_path(path)
        if self._path is None:
            raise VideoOpenError("No path provided to VideoReader.open")
        if not self._path.is_file():
            raise VideoOpenError(f"Video file not found: {self._path}", path=str(self._path))
        if self._backend is None:
            self._backend = select_backend(
                self._path,
                prefer_pyav=self._prefer_pyav,
                video_id=self._video_id,
            )
            self._owned_backend = True
        if not self._backend.is_open():
            self._backend.open(self._path)
        self._metadata = self._backend.probe()
        if self._video_id:
            self._metadata = self._metadata.model_copy(update={"video_id": self._video_id})
        else:
            self._video_id = self._metadata.video_id
        self._closed = False
        return self

    def close(self) -> None:
        if self._backend is not None and self._owned_backend:
            self._backend.close()
        self._closed = True

    def __enter__(self) -> Self:
        if not self.is_open:
            self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def metadata(self) -> VideoMetadata:
        self._require_open()
        assert self._metadata is not None
        return self._metadata

    def frame_count(self) -> int | None:
        self._require_open()
        assert self._backend is not None
        return self._backend.frame_count()

    def fps(self) -> float | None:
        self._require_open()
        assert self._backend is not None
        return self._backend.fps()

    def seek(self, frame_index: int) -> None:
        self._require_open()
        assert self._backend is not None
        self._backend.seek(frame_index)

    def read(self) -> FrameInfo | None:
        """Read next frame after current cursor."""
        self._require_open()
        assert self._backend is not None
        try:
            return self._backend.read_next()
        except Exception as exc:  # noqa: BLE001
            raise VideoReadError(str(exc)) from exc

    def read_at(self, frame_index: int) -> FrameInfo | None:
        self._require_open()
        assert self._backend is not None
        try:
            return self._backend.read_at(frame_index)
        except Exception as exc:  # noqa: BLE001
            raise VideoReadError(str(exc)) from exc

    def read_range(self, frame_range: FrameRange) -> FrameBatch:
        frames: list[FrameInfo] = []
        for index in range(frame_range.start_index, frame_range.end_index):
            frame = self.read_at(index)
            if frame is None:
                break
            frames.append(frame)
        return FrameBatch(
            video_id=self.video_id or "unknown",
            frames=frames,
            start_index=frame_range.start_index,
            end_index=frame_range.start_index + len(frames),
        )

    def __iter__(self) -> Iterator[FrameInfo]:
        self.seek(0)
        while True:
            frame = self.read()
            if frame is None:
                break
            yield frame

    def _require_open(self) -> None:
        if not self.is_open:
            raise VideoOpenError("VideoReader is not open")
