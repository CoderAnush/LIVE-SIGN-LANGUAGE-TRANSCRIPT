"""Sequential video streaming control (files only — no webcam / live capture)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from signverse.video.exceptions import VideoReadError
from signverse.video.models import FrameInfo
from signverse.video.types import StreamState

if TYPE_CHECKING:
    from signverse.video.reader import VideoReader


class VideoStream:
    """Pause / resume / seek / stop over structural frame streaming."""

    def __init__(self, reader: VideoReader) -> None:
        self.reader = reader
        self._state = StreamState.IDLE
        self._position = 0

    @property
    def state(self) -> StreamState:
        return self._state

    @property
    def position(self) -> int:
        return self._position

    def play(self) -> None:
        if not self.reader.is_open:
            self.reader.open()
        self._state = StreamState.PLAYING

    def pause(self) -> None:
        if self._state is StreamState.PLAYING:
            self._state = StreamState.PAUSED

    def resume(self) -> None:
        if self._state is StreamState.PAUSED:
            self._state = StreamState.PLAYING

    def stop(self) -> None:
        self._state = StreamState.STOPPED
        self._position = 0
        if self.reader.is_open:
            self.reader.seek(0)

    def seek(self, frame_index: int) -> None:
        if not self.reader.is_open:
            self.reader.open()
        self.reader.seek(frame_index)
        self._position = frame_index
        if self._state is StreamState.STOPPED:
            self._state = StreamState.PAUSED

    def close(self) -> None:
        self.stop()
        self.reader.close()
        self._state = StreamState.CLOSED

    def next_frame(self) -> FrameInfo | None:
        if self._state is StreamState.STOPPED or self._state is StreamState.CLOSED:
            return None
        if self._state is StreamState.IDLE:
            self.play()
        if self._state is StreamState.PAUSED:
            return None
        try:
            frame = self.reader.read_at(self._position)
        except Exception as exc:  # noqa: BLE001
            raise VideoReadError(str(exc)) from exc
        if frame is None:
            self._state = StreamState.STOPPED
            return None
        self._position += 1
        return frame

    def frames(self) -> Iterator[FrameInfo]:
        """Generator yielding frames while playing."""
        self.play()
        while self._state is StreamState.PLAYING:
            frame = self.next_frame()
            if frame is None:
                break
            yield frame
