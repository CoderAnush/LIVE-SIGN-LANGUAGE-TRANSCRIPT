"""Video validation — structural media checks only."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from signverse.video.metadata import MetadataExtractor
from signverse.video.models import (
    ValidationIssue,
    VideoFile,
    VideoMetadata,
    VideoValidationReport,
)
from signverse.video.types import ValidationSeverity, ValidationStatus
from signverse.video.utils import compute_checksum, ensure_path, file_size, is_video_file


class VideoValidator:
    """Validate registered videos and optional annotation linkage."""

    def __init__(self, *, extractor: MetadataExtractor | None = None) -> None:
        self.extractor = extractor or MetadataExtractor()

    def validate_path(
        self,
        path: Path | str,
        *,
        video_id: str | None = None,
        expected_checksum: str | None = None,
        require_probe: bool = False,
        annotation_ids: set[str] | None = None,
    ) -> VideoValidationReport:
        resolved = ensure_path(path)
        vid = video_id or resolved.stem
        issues: list[ValidationIssue] = []
        metadata: VideoMetadata | None = None

        if not resolved.exists():
            issues.append(
                ValidationIssue(
                    code="file_missing",
                    message=f"file does not exist: {resolved}",
                    location=str(resolved),
                )
            )
            return self._report(vid, str(resolved), issues, None)

        if not resolved.is_file():
            issues.append(
                ValidationIssue(
                    code="not_a_file",
                    message=f"path is not a file: {resolved}",
                    location=str(resolved),
                )
            )
            return self._report(vid, str(resolved), issues, None)

        size = file_size(resolved)
        if size == 0:
            issues.append(
                ValidationIssue(
                    code="zero_byte",
                    message="file is zero bytes",
                    location=str(resolved),
                )
            )

        if not is_video_file(resolved):
            issues.append(
                ValidationIssue(
                    code="unknown_extension",
                    message=f"extension '{resolved.suffix}' is not a known video type",
                    severity=ValidationSeverity.WARNING,
                    location=str(resolved),
                )
            )

        try:
            metadata = self.extractor.extract(resolved, video_id=vid)
        except Exception as exc:  # noqa: BLE001
            issues.append(
                ValidationIssue(
                    code="unreadable",
                    message=f"failed to probe video: {exc}",
                    location=str(resolved),
                )
            )
            if require_probe:
                return self._report(vid, str(resolved), issues, None)
        else:
            self._check_metadata(metadata, issues, require_probe=require_probe)

        if expected_checksum:
            actual = compute_checksum(resolved)
            if actual.lower() != expected_checksum.lower():
                issues.append(
                    ValidationIssue(
                        code="checksum_mismatch",
                        message="checksum does not match expected value",
                        location=str(resolved),
                    )
                )
            elif metadata is not None:
                metadata = metadata.model_copy(update={"checksum": actual})

        if annotation_ids is not None and vid not in annotation_ids:
            issues.append(
                ValidationIssue(
                    code="missing_annotation",
                    message=f"video_id '{vid}' has no matching annotation",
                    severity=ValidationSeverity.WARNING,
                    location=vid,
                )
            )

        return self._report(vid, str(resolved), issues, metadata)

    def validate_file(
        self,
        video: VideoFile,
        *,
        expected_checksum: str | None = None,
        annotation_ids: set[str] | None = None,
    ) -> VideoValidationReport:
        return self.validate_path(
            video.path,
            video_id=video.video_id,
            expected_checksum=expected_checksum,
            annotation_ids=annotation_ids,
        )

    def validate_many(
        self,
        videos: list[VideoFile],
        *,
        annotation_ids: set[str] | None = None,
    ) -> list[VideoValidationReport]:
        reports = [self.validate_file(v, annotation_ids=annotation_ids) for v in videos]
        id_counts = Counter(v.video_id for v in videos)
        path_counts = Counter(ensure_path(v.path).as_posix() for v in videos)
        for report, video in zip(reports, videos, strict=True):
            if id_counts[video.video_id] > 1:
                report.issues.append(
                    ValidationIssue(
                        code="duplicate_id",
                        message=f"duplicate video_id '{video.video_id}'",
                        location=video.video_id,
                    )
                )
            path_key = ensure_path(video.path).as_posix()
            if path_counts[path_key] > 1:
                report.issues.append(
                    ValidationIssue(
                        code="duplicate_path",
                        message=f"duplicate path '{path_key}'",
                        location=path_key,
                    )
                )
            report.status = self._status(report.issues)
        return reports

    def _check_metadata(
        self,
        metadata: VideoMetadata,
        issues: list[ValidationIssue],
        *,
        require_probe: bool,
    ) -> None:
        if metadata.size_bytes == 0:
            issues.append(
                ValidationIssue(
                    code="zero_byte",
                    message="metadata reports zero size",
                    location=metadata.path,
                )
            )
        if metadata.fps is not None and metadata.fps <= 0:
            issues.append(
                ValidationIssue(
                    code="invalid_fps",
                    message=f"invalid fps={metadata.fps}",
                    location=metadata.video_id,
                )
            )
        if metadata.duration_sec is not None and metadata.duration_sec < 0:
            issues.append(
                ValidationIssue(
                    code="invalid_duration",
                    message=f"invalid duration={metadata.duration_sec}",
                    location=metadata.video_id,
                )
            )
        if metadata.frame_count is not None and metadata.frame_count < 0:
            issues.append(
                ValidationIssue(
                    code="invalid_frame_count",
                    message=f"invalid frame_count={metadata.frame_count}",
                    location=metadata.video_id,
                )
            )
        if metadata.width is not None and metadata.width <= 0:
            issues.append(
                ValidationIssue(
                    code="invalid_resolution",
                    message=f"invalid width={metadata.width}",
                    location=metadata.video_id,
                )
            )
        if metadata.height is not None and metadata.height <= 0:
            issues.append(
                ValidationIssue(
                    code="invalid_resolution",
                    message=f"invalid height={metadata.height}",
                    location=metadata.video_id,
                )
            )
        if metadata.codec is None and require_probe:
            issues.append(
                ValidationIssue(
                    code="codec_unknown",
                    message="codec could not be determined",
                    severity=ValidationSeverity.WARNING,
                    location=metadata.video_id,
                )
            )
        if (
            metadata.backend == "file_probe"
            and metadata.frame_count is None
            and require_probe
        ):
            issues.append(
                ValidationIssue(
                    code="incomplete_probe",
                    message="file probe could not determine frame structure",
                    severity=ValidationSeverity.WARNING,
                    location=metadata.video_id,
                )
            )

    def _status(self, issues: list[ValidationIssue]) -> ValidationStatus:
        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            return ValidationStatus.INVALID
        if warnings:
            return ValidationStatus.WARNINGS
        return ValidationStatus.VALID

    def _report(
        self,
        video_id: str,
        path: str,
        issues: list[ValidationIssue],
        metadata: VideoMetadata | None,
    ) -> VideoValidationReport:
        return VideoValidationReport(
            video_id=video_id,
            path=path,
            status=self._status(issues),
            issues=issues,
            metadata=metadata,
        )
