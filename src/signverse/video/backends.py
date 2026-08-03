"""Decoder/probe backends — no OpenCV, no MediaPipe, no color conversion."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from signverse.video.exceptions import VideoBackendError, VideoOpenError, VideoSeekError
from signverse.video.models import FrameInfo, VideoMetadata
from signverse.video.types import VideoBackendKind
from signverse.video.utils import (
    aspect_ratio,
    compute_checksum,
    ensure_path,
    file_ctime,
    file_mtime,
    file_size,
    timestamp_for_index,
)


class VideoBackend(ABC):
    """Low-level video access port used by :class:`VideoReader`."""

    kind: VideoBackendKind

    @abstractmethod
    def open(self, path: Path) -> None: ...

    @abstractmethod
    def close(self) -> None: ...

    @abstractmethod
    def is_open(self) -> bool: ...

    @abstractmethod
    def probe(self) -> VideoMetadata: ...

    @abstractmethod
    def frame_count(self) -> int | None: ...

    @abstractmethod
    def fps(self) -> float | None: ...

    @abstractmethod
    def seek(self, frame_index: int) -> None: ...

    @abstractmethod
    def read_next(self) -> FrameInfo | None: ...

    @abstractmethod
    def read_at(self, frame_index: int) -> FrameInfo | None: ...


class FileProbeBackend(VideoBackend):
    """Filesystem + optional soft container hints (no decode)."""

    kind = VideoBackendKind.FILE_PROBE

    def __init__(self, *, video_id: str | None = None, checksum: bool = False) -> None:
        self._path: Path | None = None
        self._open = False
        self._cursor = 0
        self._video_id = video_id
        self._checksum = checksum
        self._declared_frames: int | None = None
        self._declared_fps: float | None = None

    def open(self, path: Path) -> None:
        resolved = ensure_path(path)
        if not resolved.is_file():
            raise VideoOpenError(f"Video file not found: {resolved}", path=str(resolved))
        self._path = resolved
        self._open = True
        self._cursor = 0
        if self._video_id is None:
            self._video_id = resolved.stem

    def close(self) -> None:
        self._open = False
        self._path = None
        self._cursor = 0

    def is_open(self) -> bool:
        return self._open and self._path is not None

    def declare_structure(
        self,
        *,
        frame_count: int | None = None,
        fps: float | None = None,
    ) -> None:
        """Allow registry/synthetic metadata injection without inventing payloads."""
        self._declared_frames = frame_count
        self._declared_fps = fps

    def probe(self) -> VideoMetadata:
        self._require_open()
        assert self._path is not None
        size = file_size(self._path)
        video_id = self._video_id or self._path.stem
        checksum = compute_checksum(self._path) if self._checksum else None
        return VideoMetadata(
            video_id=video_id,
            path=str(self._path),
            fps=self._declared_fps,
            duration_sec=(
                (self._declared_frames / self._declared_fps)
                if self._declared_frames is not None
                and self._declared_fps is not None
                and self._declared_fps > 0
                else None
            ),
            frame_count=self._declared_frames,
            container=self._path.suffix.lstrip(".").lower() or None,
            size_bytes=size,
            checksum=checksum,
            created_at=file_ctime(self._path),
            modified_at=file_mtime(self._path),
            backend=self.kind.value,
        )

    def frame_count(self) -> int | None:
        return self._declared_frames

    def fps(self) -> float | None:
        return self._declared_fps

    def seek(self, frame_index: int) -> None:
        self._require_open()
        if frame_index < 0:
            raise VideoSeekError(f"Invalid frame index: {frame_index}")
        if self._declared_frames is not None and frame_index > self._declared_frames:
            raise VideoSeekError(
                f"Seek beyond frame_count={self._declared_frames}: {frame_index}"
            )
        self._cursor = frame_index

    def read_next(self) -> FrameInfo | None:
        self._require_open()
        if self._declared_frames is not None and self._cursor >= self._declared_frames:
            return None
        # Without a decode backend we only emit structure (no RGB conversion).
        if self._declared_frames is None:
            return None
        info = self._frame_at(self._cursor)
        self._cursor += 1
        return info

    def read_at(self, frame_index: int) -> FrameInfo | None:
        self.seek(frame_index)
        return self.read_next()

    def _frame_at(self, index: int) -> FrameInfo:
        assert self._path is not None
        fps = self._declared_fps
        return FrameInfo(
            frame_index=index,
            video_id=self._video_id or self._path.stem,
            timestamp_sec=timestamp_for_index(index, fps),
            attributes={"backend": self.kind.value, "decoded": False},
        )

    def _require_open(self) -> None:
        if not self.is_open():
            raise VideoBackendError("FileProbeBackend is not open")


class SyntheticBackend(VideoBackend):
    """Deterministic in-process backend for tests / declared streams (no filesystem decode)."""

    kind = VideoBackendKind.SYNTHETIC

    def __init__(
        self,
        *,
        video_id: str = "synthetic",
        frame_count: int = 30,
        fps: float = 30.0,
        width: int = 64,
        height: int = 64,
        codec: str = "synthetic",
        path: Path | None = None,
    ) -> None:
        if frame_count < 0:
            raise ValueError("frame_count must be >= 0")
        if fps <= 0:
            raise ValueError("fps must be > 0")
        self.video_id = video_id
        self._frame_count = frame_count
        self._fps = fps
        self._width = width
        self._height = height
        self._codec = codec
        self._path = path
        self._open = False
        self._cursor = 0

    def open(self, path: Path) -> None:
        self._path = ensure_path(path) if path else self._path
        self._open = True
        self._cursor = 0
        if self.video_id == "synthetic" and self._path is not None:
            self.video_id = self._path.stem

    def close(self) -> None:
        self._open = False
        self._cursor = 0

    def is_open(self) -> bool:
        return self._open

    def probe(self) -> VideoMetadata:
        self._require_open()
        path_str = str(self._path) if self._path is not None else f"synthetic://{self.video_id}"
        size = file_size(self._path) if self._path is not None and self._path.is_file() else 0
        return VideoMetadata(
            video_id=self.video_id,
            path=path_str,
            fps=self._fps,
            duration_sec=self._frame_count / self._fps if self._fps else None,
            frame_count=self._frame_count,
            width=self._width,
            height=self._height,
            aspect_ratio=aspect_ratio(self._width, self._height),
            codec=self._codec,
            container=(self._path.suffix.lstrip(".").lower() if self._path else "synthetic"),
            size_bytes=size,
            created_at=file_ctime(self._path) if self._path and self._path.is_file() else None,
            modified_at=file_mtime(self._path) if self._path and self._path.is_file() else None,
            backend=self.kind.value,
        )

    def frame_count(self) -> int | None:
        return self._frame_count

    def fps(self) -> float | None:
        return self._fps

    def seek(self, frame_index: int) -> None:
        self._require_open()
        if frame_index < 0 or frame_index > self._frame_count:
            raise VideoSeekError(f"Invalid seek index {frame_index}")
        self._cursor = frame_index

    def read_next(self) -> FrameInfo | None:
        self._require_open()
        if self._cursor >= self._frame_count:
            return None
        info = FrameInfo(
            frame_index=self._cursor,
            video_id=self.video_id,
            timestamp_sec=timestamp_for_index(self._cursor, self._fps),
            pts=self._cursor,
            keyframe=self._cursor % max(int(self._fps), 1) == 0,
            width=self._width,
            height=self._height,
            payload_size=0,
            attributes={"backend": self.kind.value, "decoded": False},
        )
        self._cursor += 1
        return info

    def read_at(self, frame_index: int) -> FrameInfo | None:
        self.seek(frame_index)
        return self.read_next()

    def _require_open(self) -> None:
        if not self._open:
            raise VideoBackendError("SyntheticBackend is not open")


class PyAvBackend(VideoBackend):
    """Optional PyAV backend for container metadata + structural timestamps.

    Does **not** perform OpenCV preprocessing, resize, color conversion, or
    image normalization. Frame payloads are reported as structure only
    (payload_size when available).
    """

    kind = VideoBackendKind.PYAV

    def __init__(self, *, video_id: str | None = None) -> None:
        self._video_id = video_id
        self._path: Path | None = None
        self._container: object | None = None
        self._stream: object | None = None
        self._packet_iter: object | None = None
        self._frame_iter: object | None = None
        self._cursor = 0
        self._frame_count: int | None = None
        self._fps: float | None = None
        self._width: int | None = None
        self._height: int | None = None
        self._codec: str | None = None
        self._duration: float | None = None
        self._bitrate: int | None = None
        self._color_space: str | None = None

    def open(self, path: Path) -> None:
        try:
            import av  # type: ignore[import-not-found]
        except ImportError as exc:
            raise VideoBackendError(
                "PyAV is not installed. Install optional extra: pip install 'signverse[video]' "
                "or use SyntheticBackend / FileProbeBackend."
            ) from exc
        resolved = ensure_path(path)
        if not resolved.is_file():
            raise VideoOpenError(f"Video file not found: {resolved}", path=str(resolved))
        try:
            container = av.open(str(resolved))
        except Exception as exc:  # noqa: BLE001 — surface as open error
            raise VideoOpenError(f"Failed to open container: {exc}", path=str(resolved)) from exc
        if not container.streams.video:
            container.close()
            raise VideoOpenError(f"No video stream in container: {resolved}", path=str(resolved))
        stream = container.streams.video[0]
        self._path = resolved
        self._container = container
        self._stream = stream
        self._video_id = self._video_id or resolved.stem
        self._codec = getattr(getattr(stream, "codec_context", None), "name", None)
        rate = stream.average_rate or stream.base_rate
        self._fps = float(rate) if rate else None
        self._width = int(stream.width) if stream.width else None
        self._height = int(stream.height) if stream.height else None
        if stream.frames and stream.frames > 0:
            self._frame_count = int(stream.frames)
        if stream.duration is not None and stream.time_base is not None:
            self._duration = float(stream.duration * stream.time_base)
        elif container.duration is not None:
            self._duration = float(container.duration) / 1_000_000.0
        if (
            self._frame_count is None
            and self._duration is not None
            and self._fps is not None
            and self._fps > 0
        ):
            self._frame_count = int(round(self._duration * self._fps))
        bit_rate = getattr(stream, "bit_rate", None) or getattr(container, "bit_rate", None)
        self._bitrate = int(bit_rate) if bit_rate else None
        cc = getattr(stream, "codec_context", None)
        self._color_space = str(getattr(cc, "color_space", None) or "") or None
        self._reset_iterators()
        self._cursor = 0

    def close(self) -> None:
        if self._container is not None:
            try:
                self._container.close()  # type: ignore[attr-defined]
            except Exception:  # noqa: BLE001
                pass
        self._container = None
        self._stream = None
        self._packet_iter = None
        self._frame_iter = None
        self._path = None

    def is_open(self) -> bool:
        return self._container is not None

    def probe(self) -> VideoMetadata:
        self._require_open()
        assert self._path is not None
        return VideoMetadata(
            video_id=self._video_id or self._path.stem,
            path=str(self._path),
            fps=self._fps,
            duration_sec=self._duration,
            frame_count=self._frame_count,
            width=self._width,
            height=self._height,
            aspect_ratio=aspect_ratio(self._width, self._height),
            codec=self._codec,
            container=self._path.suffix.lstrip(".").lower() or None,
            bitrate=self._bitrate,
            color_space=self._color_space,
            size_bytes=file_size(self._path),
            created_at=file_ctime(self._path),
            modified_at=file_mtime(self._path),
            backend=self.kind.value,
        )

    def frame_count(self) -> int | None:
        return self._frame_count

    def fps(self) -> float | None:
        return self._fps

    def seek(self, frame_index: int) -> None:
        self._require_open()
        if frame_index < 0:
            raise VideoSeekError(f"Invalid frame index: {frame_index}")
        # Structural seek: re-open iterators and skip (no pixel processing).
        self._reset_iterators()
        self._cursor = 0
        for _ in range(frame_index):
            info = self.read_next()
            if info is None:
                raise VideoSeekError(f"Seek past end at {frame_index}")

    def read_next(self) -> FrameInfo | None:
        self._require_open()
        if self._frame_count is not None and self._cursor >= self._frame_count:
            return None
        assert self._frame_iter is not None
        try:
            frame = next(self._frame_iter)  # type: ignore[call-overload]
        except StopIteration:
            return None
        except Exception as exc:  # noqa: BLE001
            raise VideoBackendError(f"Frame read failed: {exc}") from exc
        pts = getattr(frame, "pts", None)
        ts = None
        time_base = getattr(frame, "time_base", None) or getattr(self._stream, "time_base", None)
        if pts is not None and time_base is not None:
            try:
                ts = float(pts * time_base)
            except Exception:  # noqa: BLE001
                ts = timestamp_for_index(self._cursor, self._fps)
        else:
            ts = timestamp_for_index(self._cursor, self._fps)
        width = getattr(frame, "width", None) or self._width
        height = getattr(frame, "height", None) or self._height
        info = FrameInfo(
            frame_index=self._cursor,
            video_id=self._video_id or "unknown",
            timestamp_sec=ts,
            pts=int(pts) if pts is not None else None,
            keyframe=bool(getattr(frame, "key_frame", False)),
            width=int(width) if width else None,
            height=int(height) if height else None,
            payload_size=None,
            attributes={"backend": self.kind.value, "decoded": False},
        )
        # Explicitly drop reference; no color conversion to ndarray.
        del frame
        self._cursor += 1
        return info

    def read_at(self, frame_index: int) -> FrameInfo | None:
        self.seek(frame_index)
        return self.read_next()

    def _reset_iterators(self) -> None:
        assert self._container is not None and self._stream is not None
        # Decode video stream frames without format conversion hooks.
        self._frame_iter = self._container.decode(self._stream)  # type: ignore[attr-defined]

    def _require_open(self) -> None:
        if not self.is_open():
            raise VideoBackendError("PyAvBackend is not open")


def select_backend(
    path: Path | None = None,
    *,
    prefer_pyav: bool = True,
    synthetic: SyntheticBackend | None = None,
    video_id: str | None = None,
) -> VideoBackend:
    """Choose a backend. Synthetic forces test double; else PyAV if available."""
    if synthetic is not None:
        return synthetic
    if prefer_pyav:
        from importlib.util import find_spec

        if find_spec("av") is not None:
            return PyAvBackend(video_id=video_id)
    return FileProbeBackend(video_id=video_id)
