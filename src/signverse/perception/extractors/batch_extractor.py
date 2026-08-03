"""Batch landmark extraction helpers."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from signverse.perception.extractors.landmark_extractor import LandmarkExtractor
from signverse.perception.models.extraction_result import ExtractionResult
from signverse.perception.models.frame_result import FrameLandmarks, PerceptionFrame


class BatchExtractor:
    """Extract landmarks for many frames with optional batching of results."""

    def __init__(self, extractor: LandmarkExtractor, *, batch_size: int = 32) -> None:
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        self.extractor = extractor
        self.batch_size = batch_size

    def extract(
        self,
        items: Sequence[tuple[PerceptionFrame, Any | None]],
        *,
        video_id: str | None = None,
    ) -> ExtractionResult:
        frames: list[FrameLandmarks] = []
        self.extractor.open()
        try:
            for start in range(0, len(items), self.batch_size):
                chunk = items[start : start + self.batch_size]
                frames.extend(self.extractor.extract_many(chunk))
        finally:
            self.extractor.close()
        result = ExtractionResult(
            video_id=video_id,
            backend=self.extractor.backend_name,
            frames=frames,
        )
        result.recompute_statistics()
        return result
