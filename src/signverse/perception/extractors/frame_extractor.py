"""Frame bridge from video infrastructure into perception frames."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.types import ColorSpace
from signverse.video.models import FrameInfo

if TYPE_CHECKING:
    from signverse.video.reader import VideoReader


class FrameExtractor:
    """Convert video :class:`FrameInfo` streams into :class:`PerceptionFrame` records.

    Pixel buffers are optional. When unavailable (structure-only video backends),
    frames still carry width/height for synthetic / structure pipelines.
    """

    def __init__(
        self,
        *,
        default_width: int = 64,
        default_height: int = 64,
        color_space: ColorSpace = ColorSpace.RGB,
    ) -> None:
        self.default_width = default_width
        self.default_height = default_height
        self.color_space = color_space

    def from_frame_info(self, info: FrameInfo) -> PerceptionFrame:
        return PerceptionFrame(
            frame_index=info.frame_index,
            video_id=info.video_id,
            timestamp_sec=info.timestamp_sec,
            width=info.width or self.default_width,
            height=info.height or self.default_height,
            color_space=self.color_space,
            attributes=dict(info.attributes),
        )

    def from_reader(self, reader: VideoReader) -> Iterator[tuple[PerceptionFrame, Any | None]]:
        """Yield (frame, image) pairs. Image is None for structure-only readers."""
        meta = reader.metadata() if reader.is_open else None
        for info in reader:
            frame = self.from_frame_info(info)
            if frame.width <= 0 and meta and meta.width:
                frame = frame.model_copy(update={"width": meta.width})
            if frame.height <= 0 and meta and meta.height:
                frame = frame.model_copy(update={"height": meta.height})
            yield frame, None

    def make_blank_rgb(self, frame: PerceptionFrame) -> Any:
        """Build a blank HxWx3 RGB array when NumPy is available (for MP smoke tests)."""
        try:
            import numpy as np  # type: ignore[import-not-found]
        except ImportError:
            return None
        h, w = frame.height, frame.width
        return np.zeros((h, w, 3), dtype=np.uint8)
