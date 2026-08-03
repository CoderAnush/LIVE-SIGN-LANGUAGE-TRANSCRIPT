"""Video infrastructure exceptions."""

from __future__ import annotations

from signverse.domain.common import SignVerseError


class VideoError(SignVerseError):
    def __init__(self, message: str, *, code: str = "video_error") -> None:
        super().__init__(message, code=code)


class VideoNotFoundError(VideoError):
    def __init__(self, video_id: str) -> None:
        super().__init__(f"Video not found: {video_id}", code="video_not_found")
        self.video_id = video_id


class VideoOpenError(VideoError):
    def __init__(self, message: str, *, path: str | None = None) -> None:
        super().__init__(message, code="video_open_error")
        self.path = path


class VideoReadError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_read_error")


class VideoSeekError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_seek_error")


class VideoValidationError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_validation_error")


class VideoCacheError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_cache_error")


class VideoBackendError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_backend_error")


class VideoTransformError(VideoError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="video_transform_error")
