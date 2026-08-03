"""Lazy frame iterators."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from signverse.video.models import FrameInfo, FrameRange

if TYPE_CHECKING:
    from signverse.video.reader import VideoReader


class FrameIterator:
    """Generator-based lazy traversal over a :class:`VideoReader`."""

    def __init__(
        self,
        reader: VideoReader,
        *,
        start: int = 0,
        end: int | None = None,
        step: int = 1,
    ) -> None:
        if step <= 0:
            raise ValueError("step must be positive")
        if start < 0:
            raise ValueError("start must be >= 0")
        self._reader = reader
        self._start = start
        self._end = end
        self._step = step

    def __iter__(self) -> Iterator[FrameInfo]:
        count = self._reader.frame_count()
        end = self._end if self._end is not None else count
        if end is None:
            # Unknown length: sequential until exhausted, applying step by skipping.
            self._reader.seek(self._start)
            index = self._start
            hard_stop = self._end
            while True:
                frame = self._reader.read()
                if frame is None:
                    break
                if (index - self._start) % self._step == 0:
                    yield frame.model_copy(update={"frame_index": index})
                index += 1
                if hard_stop is not None and index >= hard_stop:
                    break
            return
        for index in range(self._start, end, self._step):
            frame = self._reader.read_at(index)
            if frame is None:
                break
            yield frame

    def window(self, start: int, end: int) -> FrameIterator:
        """Iterate exclusive window [start, end)."""
        return FrameIterator(self._reader, start=start, end=end, step=self._step)

    def as_range(self) -> FrameRange:
        end = self._end
        if end is None:
            count = self._reader.frame_count()
            end = count if count is not None else self._start
        return FrameRange(start_index=self._start, end_index=end)
