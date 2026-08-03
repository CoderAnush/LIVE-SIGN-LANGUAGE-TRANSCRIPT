"""Infrastructure-only transform interfaces (extension points)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from signverse.video.models import FrameInfo


class Transform(ABC):
    """Frame transform interface — Phase 3 ships infrastructure only.

    Implementations must not introduce MediaPipe, OpenCV image processing,
    resizing, color conversion, or augmentation in this phase.
    """

    name: str = "transform"

    @abstractmethod
    def apply(self, frame: FrameInfo) -> FrameInfo: ...

    def __call__(self, frame: FrameInfo) -> FrameInfo:
        return self.apply(frame)


class IdentityTransform(Transform):
    """No-op transform."""

    name = "identity"

    def apply(self, frame: FrameInfo) -> FrameInfo:
        return frame


class TransformPipeline(Transform):
    """Sequential composition of transforms."""

    name = "pipeline"

    def __init__(self, transforms: Sequence[Transform] | None = None) -> None:
        self.transforms = list(transforms or [])

    def apply(self, frame: FrameInfo) -> FrameInfo:
        current = frame
        for transform in self.transforms:
            current = transform(current)
        return current

    def add(self, transform: Transform) -> None:
        self.transforms.append(transform)


def compose(*transforms: Transform) -> TransformPipeline:
    """Compose transforms into a pipeline."""
    return TransformPipeline(transforms)
