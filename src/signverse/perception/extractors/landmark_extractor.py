"""Single / streaming landmark extraction to canonical models."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from typing import Any, Protocol

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionExtractionError
from signverse.perception.extractors.frame_extractor import FrameExtractor
from signverse.perception.models.extraction_result import ExtractionResult
from signverse.perception.models.frame_result import FrameLandmarks, PerceptionFrame
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.types import ColorSpace, PerceptionBackendKind


class PerceptionEngine(Protocol):
    kind: PerceptionBackendKind

    def open(self) -> None: ...

    def close(self) -> None: ...

    def process_rgb(self, image: Any, *, frame: PerceptionFrame) -> HolisticLandmarks: ...


class LandmarkExtractor:
    """Video/frame → :class:`HolisticLandmarks` without feature engineering."""

    def __init__(
        self,
        engine: PerceptionEngine,
        *,
        config: PerceptionConfig | None = None,
        frame_extractor: FrameExtractor | None = None,
    ) -> None:
        self.engine = engine
        self.config = config or PerceptionConfig()
        self.frame_extractor = frame_extractor or FrameExtractor()
        self._opened = False

    @property
    def backend_name(self) -> str:
        return str(self.engine.kind.value)

    def open(self) -> None:
        self.engine.open()
        self._opened = True

    def close(self) -> None:
        self.engine.close()
        self._opened = False

    def __enter__(self) -> LandmarkExtractor:
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def extract_frame(
        self,
        frame: PerceptionFrame,
        image: Any | None = None,
    ) -> FrameLandmarks:
        if not self._opened:
            self.open()
        working_image = image
        if working_image is None:
            working_image = self.frame_extractor.make_blank_rgb(frame)
        if working_image is None and self.engine.kind is not PerceptionBackendKind.SYNTHETIC:
            raise PerceptionExtractionError(
                "No pixel buffer available for MediaPipe extraction. "
                "Provide an RGB image array or use the synthetic backend."
            )
        if working_image is not None and frame.color_space is ColorSpace.BGR:
            # Convert only for MediaPipe input contract — not feature engineering.
            try:
                import numpy as np  # type: ignore[import-not-found]

                arr = np.asarray(working_image)
                if arr.ndim == 3 and arr.shape[2] == 3:
                    working_image = arr[..., ::-1].copy()
            except ImportError:
                pass
        try:
            landmarks = self.engine.process_rgb(working_image, frame=frame)
        except Exception as exc:  # noqa: BLE001
            raise PerceptionExtractionError(str(exc)) from exc
        return FrameLandmarks(
            frame=frame,
            landmarks=landmarks,
            metadata=landmarks.metadata,
        )

    def extract_many(
        self,
        items: Sequence[tuple[PerceptionFrame, Any | None]],
    ) -> list[FrameLandmarks]:
        return [self.extract_frame(frame, image) for frame, image in items]

    def extract_stream(
        self,
        items: Iterable[tuple[PerceptionFrame, Any | None]],
    ) -> Iterator[FrameLandmarks]:
        for frame, image in items:
            yield self.extract_frame(frame, image)

    def extract_video_result(
        self,
        items: Iterable[tuple[PerceptionFrame, Any | None]],
        *,
        video_id: str | None = None,
    ) -> ExtractionResult:
        frames = list(self.extract_stream(items))
        result = ExtractionResult(
            video_id=video_id,
            backend=self.backend_name,
            frames=frames,
        )
        result.recompute_statistics()
        return result
