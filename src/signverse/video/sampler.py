"""Frame sampling strategies — indices only; no resize / color conversion."""

from __future__ import annotations

import random
from collections.abc import Iterator
from typing import TYPE_CHECKING

from signverse.video.models import FrameInfo, FrameReference
from signverse.video.types import SampleMode
from signverse.video.utils import timestamp_for_index

if TYPE_CHECKING:
    from signverse.video.reader import VideoReader


class FrameSampler:
    """Compute sample indices and optionally materialize structural frames."""

    def __init__(
        self,
        reader: VideoReader,
        *,
        mode: SampleMode | str = SampleMode.ORIGINAL,
        every_n: int = 1,
        target_fps: float | None = None,
        fixed_interval: int = 1,
        time_interval_sec: float | None = None,
        max_samples: int | None = None,
        seed: int | None = None,
    ) -> None:
        self.reader = reader
        self.mode = SampleMode(mode)
        self.every_n = max(1, every_n)
        self.target_fps = target_fps
        self.fixed_interval = max(1, fixed_interval)
        self.time_interval_sec = time_interval_sec
        self.max_samples = max_samples
        self.seed = seed

    def indices(self) -> list[int]:
        count = self.reader.frame_count()
        fps = self.reader.fps()
        if count is None or count <= 0:
            return []
        mode = self.mode
        if mode is SampleMode.ORIGINAL:
            selected = list(range(count))
        elif mode is SampleMode.EVERY_N:
            selected = list(range(0, count, self.every_n))
        elif mode is SampleMode.FIXED_INTERVAL:
            selected = list(range(0, count, self.fixed_interval))
        elif mode is SampleMode.TARGET_FPS:
            if not fps or not self.target_fps or self.target_fps <= 0:
                selected = list(range(count))
            else:
                step = max(1, int(round(fps / self.target_fps)))
                selected = list(range(0, count, step))
        elif mode is SampleMode.TIME_INTERVAL:
            if not fps or not self.time_interval_sec or self.time_interval_sec <= 0:
                selected = list(range(count))
            else:
                step = max(1, int(round(fps * self.time_interval_sec)))
                selected = list(range(0, count, step))
        elif mode is SampleMode.RANDOM:
            rng = random.Random(self.seed)
            selected = list(range(count))
            rng.shuffle(selected)
            if self.max_samples is not None:
                selected = sorted(selected[: self.max_samples])
            else:
                selected = sorted(selected)
            return selected
        elif mode is SampleMode.DETERMINISTIC:
            rng = random.Random(self.seed if self.seed is not None else 0)
            selected = list(range(count))
            rng.shuffle(selected)
            if self.max_samples is not None:
                selected = sorted(selected[: self.max_samples])
            else:
                selected = sorted(selected)
            return selected
        else:
            selected = list(range(count))

        if self.max_samples is not None:
            selected = selected[: self.max_samples]
        return selected

    def references(self) -> list[FrameReference]:
        fps = self.reader.fps()
        video_id = self.reader.video_id or "unknown"
        path = str(self.reader.path) if self.reader.path else None
        return [
            FrameReference(
                video_id=video_id,
                frame_index=i,
                timestamp_sec=timestamp_for_index(i, fps),
                source_path=path,
            )
            for i in self.indices()
        ]

    def frames(self) -> Iterator[FrameInfo]:
        for index in self.indices():
            frame = self.reader.read_at(index)
            if frame is not None:
                yield frame
