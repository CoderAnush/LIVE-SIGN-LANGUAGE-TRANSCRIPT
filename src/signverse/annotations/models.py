"""Canonical annotation models (dataset-independent)."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from signverse.annotations.schema import ANNOTATION_SCHEMA_VERSION
from signverse.annotations.utils import utc_now


class SplitName(StrEnum):
    TRAIN = "train"
    VAL = "val"
    DEV = "dev"
    TEST = "test"
    UNLABELED = "unlabeled"
    UNKNOWN = "unknown"


class Provenance(BaseModel):
    """Versioning metadata required on every canonical annotation object."""

    dataset: str
    version: str = "0.0.0"
    schema_version: str = ANNOTATION_SCHEMA_VERSION
    source: str
    timestamp: datetime = Field(default_factory=utc_now)

    @field_validator("dataset", "source")
    @classmethod
    def _non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must be non-empty")
        return cleaned


class SignerMetadata(BaseModel):
    signer_id: str
    provenance: Provenance
    dominant_hand: str | None = None
    notes: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class VideoMetadata(BaseModel):
    """Canonical video metadata (not dataset-native structs)."""

    video_id: str
    provenance: Provenance
    uri: str | None = None
    duration_sec: float | None = Field(default=None, ge=0)
    fps: float | None = Field(default=None, gt=0)
    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)
    frame_count: int | None = Field(default=None, ge=0)
    language: str | None = None
    checksum: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)


class SplitMetadata(BaseModel):
    split: SplitName | str
    provenance: Provenance
    video_ids: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)


class FrameAnnotation(BaseModel):
    """Optional frame-level label (rare; continuous corpora usually omit)."""

    frame_index: int = Field(ge=0)
    provenance: Provenance
    label: str | None = None
    start_sec: float | None = Field(default=None, ge=0)
    end_sec: float | None = Field(default=None, ge=0)
    confidence: float | None = Field(default=None, ge=0, le=1)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _ordered(self) -> FrameAnnotation:
        if (
            self.start_sec is not None
            and self.end_sec is not None
            and self.end_sec < self.start_sec
        ):
            raise ValueError("end_sec must be >= start_sec")
        return self


class GlossAnnotation(BaseModel):
    gloss_id: str
    provenance: Provenance
    gloss: str
    start_sec: float | None = Field(default=None, ge=0)
    end_sec: float | None = Field(default=None, ge=0)
    order: int | None = Field(default=None, ge=0)
    confidence: float | None = Field(default=None, ge=0, le=1)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @field_validator("gloss")
    @classmethod
    def _gloss_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("gloss must be non-empty")
        return cleaned

    @model_validator(mode="after")
    def _ordered_times(self) -> GlossAnnotation:
        if (
            self.start_sec is not None
            and self.end_sec is not None
            and self.end_sec < self.start_sec
        ):
            raise ValueError("end_sec must be >= start_sec")
        return self


class SentenceAnnotation(BaseModel):
    sentence_id: str
    provenance: Provenance
    text: str | None = None
    gloss_sequence: list[str] = Field(default_factory=list)
    language: str | None = None
    start_sec: float | None = Field(default=None, ge=0)
    end_sec: float | None = Field(default=None, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)


class VideoAnnotation(BaseModel):
    """Top-level unit consumed by future training / evaluation phases."""

    video_id: str
    provenance: Provenance
    video: VideoMetadata
    split: SplitName | str = SplitName.UNKNOWN
    signer: SignerMetadata | None = None
    glosses: list[GlossAnnotation] = Field(default_factory=list)
    sentences: list[SentenceAnnotation] = Field(default_factory=list)
    frames: list[FrameAnnotation] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)


class DatasetMetadata(BaseModel):
    dataset_id: str
    provenance: Provenance
    display_name: str | None = None
    languages: list[str] = Field(default_factory=list)
    splits: list[SplitMetadata] = Field(default_factory=list)
    video_count: int | None = Field(default=None, ge=0)
    attributes: dict[str, Any] = Field(default_factory=dict)


class AnnotationBundle(BaseModel):
    """Collection of canonical annotations for one dataset load."""

    dataset: DatasetMetadata
    videos: list[VideoAnnotation] = Field(default_factory=list)
    signers: list[SignerMetadata] = Field(default_factory=list)

    def video_ids(self) -> list[str]:
        return [v.video_id for v in self.videos]
