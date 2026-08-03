"""Video processing infrastructure (Phase 3) — no MediaPipe / OpenCV preprocessing."""

from __future__ import annotations

from signverse.video.cache import VideoCache
from signverse.video.constants import VIDEO_SCHEMA_VERSION
from signverse.video.discovery import VideoDiscovery
from signverse.video.iterator import FrameIterator
from signverse.video.loader import VideoLoader
from signverse.video.metadata import MetadataExtractor
from signverse.video.models import (
    FrameBatch,
    FrameInfo,
    FrameRange,
    FrameReference,
    VideoFile,
    VideoMetadata,
    VideoStatistics,
    VideoValidationReport,
)
from signverse.video.reader import VideoReader
from signverse.video.registry import VideoRegistry
from signverse.video.sampler import FrameSampler
from signverse.video.stream import VideoStream
from signverse.video.transforms import IdentityTransform, Transform, TransformPipeline, compose
from signverse.video.validator import VideoValidator

__all__ = [
    "VIDEO_SCHEMA_VERSION",
    "FrameBatch",
    "FrameInfo",
    "FrameIterator",
    "FrameRange",
    "FrameReference",
    "FrameSampler",
    "IdentityTransform",
    "MetadataExtractor",
    "Transform",
    "TransformPipeline",
    "VideoCache",
    "VideoDiscovery",
    "VideoFile",
    "VideoLoader",
    "VideoMetadata",
    "VideoReader",
    "VideoRegistry",
    "VideoStatistics",
    "VideoStream",
    "VideoValidationReport",
    "VideoValidator",
    "compose",
]
