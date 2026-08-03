"""Typed schemas for dataset configs, manifests, metadata, and reports."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class DatasetTier(StrEnum):
    PRIMARY = "primary"
    OPTIONAL = "optional"


class ValidationStatus(StrEnum):
    """Lifecycle status of a local dataset installation."""

    UNKNOWN = "unknown"
    NOT_PRESENT = "not_present"
    PRESENT_UNVALIDATED = "present_unvalidated"
    VALID = "valid"
    INVALID = "invalid"
    PARTIAL = "partial"


class CommercialUse(StrEnum):
    ALLOWED = "allowed"
    RESTRICTED = "restricted"
    FORBIDDEN = "forbidden"
    UNKNOWN = "unknown"


class RedistributionPolicy(StrEnum):
    ALLOWED = "allowed"
    RESTRICTED = "restricted"
    FORBIDDEN = "forbidden"
    UNKNOWN = "unknown"


class LicenseInfo(BaseModel):
    """License and attribution constraints for a dataset."""

    name: str
    spdx: str | None = None
    url: str | None = None
    commercial_use: CommercialUse = CommercialUse.UNKNOWN
    attribution_required: bool = True
    redistribution: RedistributionPolicy = RedistributionPolicy.UNKNOWN
    notes: str | None = None


class SourceInfo(BaseModel):
    organization: str | None = None
    homepage: str | None = None
    download_url: str | None = None
    paper_url: str | None = None
    citation: str | None = None


class LayoutSpec(BaseModel):
    """Expected on-disk layout relative to the dataset raw root."""

    raw_subdir: str
    expected_directories: list[str] = Field(default_factory=list)
    expected_files: list[str] = Field(default_factory=list)
    annotation_files: list[str] = Field(default_factory=list)
    optional_files: list[str] = Field(default_factory=list)


class ValidationRules(BaseModel):
    require_raw_root: bool = True
    require_all_expected_directories: bool = True
    require_all_expected_files: bool = True
    require_annotation_files: bool = True
    detect_duplicate_filenames: bool = True
    max_duplicate_report: int = 50


class IntegritySpec(BaseModel):
    """Optional checksums. Null means not yet registered by an operator."""

    archive_sha256: str | None = None
    annotation_sha256: str | None = None


class DatasetIdentity(BaseModel):
    id: str = Field(min_length=1)
    name: str
    display_name: str | None = None
    version: str = "0.1.0"
    tier: DatasetTier = DatasetTier.PRIMARY
    language: str | None = None
    languages: list[str] = Field(default_factory=list)
    source: SourceInfo = Field(default_factory=SourceInfo)
    license: LicenseInfo

    @field_validator("id")
    @classmethod
    def _normalize_id(cls, value: str) -> str:
        normalized = value.strip().lower().replace(" ", "_")
        if not normalized:
            raise ValueError("dataset id must be non-empty")
        return normalized


class DatasetConfig(BaseModel):
    """Full dataset configuration loaded from YAML."""

    dataset: DatasetIdentity
    layout: LayoutSpec
    validation: ValidationRules = Field(default_factory=ValidationRules)
    integrity: IntegritySpec = Field(default_factory=IntegritySpec)


class DatasetManifest(BaseModel):
    """Persistent per-dataset manifest (manifest.json)."""

    dataset_name: str
    dataset_id: str
    version: str
    source: SourceInfo
    license: LicenseInfo
    download_url: str | None = None
    citation: str | None = None
    number_of_videos: int | None = None
    number_of_classes: int | None = None
    languages: list[str] = Field(default_factory=list)
    checksum: str | None = None
    last_update: datetime | None = None
    expected_directory_layout: LayoutSpec
    missing_files: list[str] = Field(default_factory=list)
    validation_status: ValidationStatus = ValidationStatus.UNKNOWN
    raw_path: str | None = None
    config_path: str | None = None
    notes: str | None = None

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json")


class VideoMetadata(BaseModel):
    """Schema for per-video metadata records.

    Phase 1 defines the contract only. Instances are created later when
    inventories are built from real on-disk content — never fabricated here.
    """

    video_id: str
    dataset: str
    split: str | None = None
    language: str | None = None
    signer_id: str | None = None
    duration: float | None = Field(default=None, ge=0)
    fps: float | None = Field(default=None, gt=0)
    resolution: str | None = None
    frame_count: int | None = Field(default=None, ge=0)
    license: str | None = None
    checksum: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ValidationIssue(BaseModel):
    severity: str  # error | warning | info
    code: str
    message: str
    path: str | None = None


class ValidationReport(BaseModel):
    dataset_id: str
    status: ValidationStatus
    raw_root: str | None
    checked_at: datetime
    issues: list[ValidationIssue] = Field(default_factory=list)
    missing_files: list[str] = Field(default_factory=list)
    missing_directories: list[str] = Field(default_factory=list)
    duplicate_filenames: list[str] = Field(default_factory=list)
    checksum_ok: bool | None = None

    @property
    def ok(self) -> bool:
        return self.status == ValidationStatus.VALID

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "error")


class DiscoveredDataset(BaseModel):
    dataset_id: str
    version: str | None
    directory: str
    manifest_path: str | None
    validation_status: ValidationStatus
    config_found: bool
    has_raw_content: bool
