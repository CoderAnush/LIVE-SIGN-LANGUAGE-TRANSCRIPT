"""Canonical video infrastructure models (fully typed)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from signverse.video.constants import VIDEO_SCHEMA_VERSION
from signverse.video.types import ValidationSeverity, ValidationStatus
from signverse.video.utils import utc_now


class VideoFile(BaseModel):
    """Registered filesystem video identity (resolved through registry, not ad-hoc paths)."""

    video_id: str
    path: str
    dataset_id: str | None = None
    split: str | None = None
    signer_id: str | None = None
    class_label: str | None = None
    uri: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)

    @field_validator("video_id", "path")
    @classmethod
    def _non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must be non-empty")
        return cleaned


class FrameInfo(BaseModel):
    """Structural frame record — no image tensors / color transforms."""

    frame_index: int = Field(ge=0)
    video_id: str
    timestamp_sec: float | None = Field(default=None, ge=0)
    pts: int | None = None
    keyframe: bool | None = None
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    # Opaque raw bytes optional; never decoded/color-converted here.
    payload_size: int | None = Field(default=None, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)


class FrameReference(BaseModel):
    """Lazy reference to a frame position inside a video."""

    video_id: str
    frame_index: int = Field(ge=0)
    timestamp_sec: float | None = Field(default=None, ge=0)
    source_path: str | None = None


class FrameRange(BaseModel):
    start_index: int = Field(ge=0)
    end_index: int = Field(ge=0)  # exclusive

    @model_validator(mode="after")
    def _ordered(self) -> FrameRange:
        if self.end_index < self.start_index:
            raise ValueError("end_index must be >= start_index")
        return self

    def __len__(self) -> int:
        return self.end_index - self.start_index


class FrameBatch(BaseModel):
    video_id: str
    frames: list[FrameInfo] = Field(default_factory=list)
    start_index: int | None = None
    end_index: int | None = None


class VideoMetadata(BaseModel):
    """Probe-level media container metadata (Phase 3). Distinct from annotation.VideoMetadata."""

    video_id: str
    path: str
    schema_version: str = VIDEO_SCHEMA_VERSION
    fps: float | None = Field(default=None, gt=0)
    duration_sec: float | None = Field(default=None, ge=0)
    frame_count: int | None = Field(default=None, ge=0)
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    aspect_ratio: float | None = Field(default=None, gt=0)
    codec: str | None = None
    container: str | None = None
    bitrate: int | None = Field(default=None, ge=0)
    color_space: str | None = None
    size_bytes: int | None = Field(default=None, ge=0)
    checksum: str | None = None
    created_at: datetime | None = None
    modified_at: datetime | None = None
    probed_at: datetime = Field(default_factory=utc_now)
    backend: str | None = None
    dataset_id: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class VideoStatistics(BaseModel):
    video_id: str
    frame_count: int | None = None
    duration_sec: float | None = None
    fps: float | None = None
    size_bytes: int | None = None
    resolution: str | None = None
    keyframe_estimate: int | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class VideoIndexEntry(BaseModel):
    video_id: str
    path: str
    dataset_id: str | None = None
    split: str | None = None
    signer_id: str | None = None
    class_label: str | None = None
    duration_sec: float | None = None
    fps: float | None = None
    frame_count: int | None = None
    width: int | None = None
    height: int | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class VideoIndex(BaseModel):
    """In-memory searchable video catalog."""

    entries: list[VideoIndexEntry] = Field(default_factory=list)
    built_at: datetime = Field(default_factory=utc_now)
    schema_version: str = VIDEO_SCHEMA_VERSION

    def ids(self) -> list[str]:
        return [e.video_id for e in self.entries]


class ValidationIssue(BaseModel):
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


class VideoValidationReport(BaseModel):
    video_id: str | None = None
    path: str | None = None
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    metadata: VideoMetadata | None = None
    checked_at: datetime = Field(default_factory=utc_now)

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class VideoCacheEntry(BaseModel):
    key: str
    kind: str
    created_at: datetime = Field(default_factory=utc_now)
    hits: int = 0
    size_hint: int | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
