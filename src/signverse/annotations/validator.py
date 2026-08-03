"""Validate canonical annotation bundles."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from enum import StrEnum

from signverse.annotations.models import AnnotationBundle, GlossAnnotation, VideoAnnotation


class ValidationSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationStatus(StrEnum):
    VALID = "valid"
    INVALID = "invalid"
    WARNINGS = "warnings"


@dataclass(slots=True)
class ValidationIssue:
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


@dataclass(slots=True)
class AnnotationValidationReport:
    dataset_id: str
    status: ValidationStatus
    issues: list[ValidationIssue] = field(default_factory=list)
    video_count: int = 0
    signer_count: int = 0

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, object]:
        return {
            "dataset_id": self.dataset_id,
            "status": self.status.value,
            "video_count": self.video_count,
            "signer_count": self.signer_count,
            "error_count": self.error_count(),
            "warning_count": self.warning_count(),
            "issues": [
                {
                    "code": i.code,
                    "message": i.message,
                    "severity": i.severity.value,
                    "location": i.location,
                }
                for i in self.issues
            ],
        }


class AnnotationValidator:
    """Structural validation over canonical models only."""

    def validate(self, bundle: AnnotationBundle) -> AnnotationValidationReport:
        issues: list[ValidationIssue] = []
        dataset_id = bundle.dataset.dataset_id
        videos = bundle.videos

        if not videos:
            issues.append(
                ValidationIssue(
                    code="empty_bundle",
                    message="Annotation bundle contains no videos",
                    severity=ValidationSeverity.ERROR,
                )
            )

        self._check_dataset_metadata(bundle, issues)
        self._check_duplicate_video_ids(videos, issues)
        self._check_labels(videos, issues)
        self._check_timestamps(videos, issues)
        self._check_split_consistency(bundle, issues)
        self._check_signer_consistency(bundle, issues)
        self._check_references(bundle, issues)

        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            status = ValidationStatus.INVALID
        elif warnings:
            status = ValidationStatus.WARNINGS
        else:
            status = ValidationStatus.VALID

        return AnnotationValidationReport(
            dataset_id=dataset_id,
            status=status,
            issues=issues,
            video_count=len(videos),
            signer_count=len(bundle.signers),
        )

    def _check_dataset_metadata(
        self,
        bundle: AnnotationBundle,
        issues: list[ValidationIssue],
    ) -> None:
        meta = bundle.dataset
        if not meta.dataset_id.strip():
            issues.append(
                ValidationIssue(
                    code="malformed_metadata",
                    message="dataset_id is empty",
                    location="dataset",
                )
            )
        if meta.provenance is None:
            issues.append(
                ValidationIssue(
                    code="malformed_metadata",
                    message="missing provenance on dataset metadata",
                    location="dataset",
                )
            )
        if meta.video_count is not None and meta.video_count != len(bundle.videos):
            issues.append(
                ValidationIssue(
                    code="video_count_mismatch",
                    message=(
                        f"dataset.video_count={meta.video_count} but bundle has "
                        f"{len(bundle.videos)} videos"
                    ),
                    severity=ValidationSeverity.WARNING,
                    location="dataset.video_count",
                )
            )
        for video in bundle.videos:
            if not video.provenance.dataset:
                issues.append(
                    ValidationIssue(
                        code="malformed_metadata",
                        message="video missing provenance.dataset",
                        location=f"video:{video.video_id}",
                    )
                )

    def _check_duplicate_video_ids(
        self,
        videos: list[VideoAnnotation],
        issues: list[ValidationIssue],
    ) -> None:
        counts = Counter(v.video_id for v in videos)
        for video_id, count in counts.items():
            if count > 1:
                issues.append(
                    ValidationIssue(
                        code="duplicate_id",
                        message=f"duplicate video_id '{video_id}' appears {count} times",
                        location=f"video:{video_id}",
                    )
                )

    def _check_labels(
        self,
        videos: list[VideoAnnotation],
        issues: list[ValidationIssue],
    ) -> None:
        for video in videos:
            has_gloss = any(g.gloss.strip() for g in video.glosses)
            has_sentence = any(
                (s.text and s.text.strip()) or s.gloss_sequence for s in video.sentences
            )
            has_frame = any(f.label and f.label.strip() for f in video.frames)
            if not (has_gloss or has_sentence or has_frame):
                issues.append(
                    ValidationIssue(
                        code="missing_label",
                        message="video has no gloss, sentence, or frame labels",
                        location=f"video:{video.video_id}",
                    )
                )
            gloss_ids = [g.gloss_id for g in video.glosses]
            for gloss_id, count in Counter(gloss_ids).items():
                if count > 1:
                    issues.append(
                        ValidationIssue(
                            code="duplicate_id",
                            message=f"duplicate gloss_id '{gloss_id}'",
                            location=f"video:{video.video_id}",
                        )
                    )

    def _check_timestamps(
        self,
        videos: list[VideoAnnotation],
        issues: list[ValidationIssue],
    ) -> None:
        for video in videos:
            for gloss in video.glosses:
                self._time_range(
                    gloss.start_sec,
                    gloss.end_sec,
                    issues,
                    location=f"video:{video.video_id}:gloss:{gloss.gloss_id}",
                )
            for sentence in video.sentences:
                self._time_range(
                    sentence.start_sec,
                    sentence.end_sec,
                    issues,
                    location=f"video:{video.video_id}:sentence:{sentence.sentence_id}",
                )
            for frame in video.frames:
                self._time_range(
                    frame.start_sec,
                    frame.end_sec,
                    issues,
                    location=f"video:{video.video_id}:frame:{frame.frame_index}",
                )
            if video.video.duration_sec is not None and video.video.duration_sec < 0:
                issues.append(
                    ValidationIssue(
                        code="invalid_timestamp",
                        message="negative duration_sec",
                        location=f"video:{video.video_id}",
                    )
                )

    def _time_range(
        self,
        start: float | None,
        end: float | None,
        issues: list[ValidationIssue],
        *,
        location: str,
    ) -> None:
        if start is not None and start < 0:
            issues.append(
                ValidationIssue(
                    code="invalid_timestamp",
                    message=f"negative start_sec={start}",
                    location=location,
                )
            )
        if end is not None and end < 0:
            issues.append(
                ValidationIssue(
                    code="invalid_timestamp",
                    message=f"negative end_sec={end}",
                    location=location,
                )
            )
        if start is not None and end is not None and end < start:
            issues.append(
                ValidationIssue(
                    code="invalid_timestamp",
                    message=f"end_sec={end} < start_sec={start}",
                    location=location,
                )
            )

    def _check_split_consistency(
        self,
        bundle: AnnotationBundle,
        issues: list[ValidationIssue],
    ) -> None:
        video_ids = {v.video_id for v in bundle.videos}
        split_seen: dict[str, str] = {}
        for video in bundle.videos:
            split_key = str(video.split)
            prior = split_seen.get(video.video_id)
            if prior is not None and prior != split_key:
                issues.append(
                    ValidationIssue(
                        code="split_inconsistency",
                        message=f"video in multiple splits: {prior} and {split_key}",
                        location=f"video:{video.video_id}",
                    )
                )
            split_seen[video.video_id] = split_key

        for split_meta in bundle.dataset.splits:
            for video_id in split_meta.video_ids:
                if video_id not in video_ids:
                    issues.append(
                        ValidationIssue(
                            code="broken_reference",
                            message=(
                                f"split '{split_meta.split}' references unknown "
                                f"video_id '{video_id}'"
                            ),
                            location=f"split:{split_meta.split}",
                        )
                    )

    def _check_signer_consistency(
        self,
        bundle: AnnotationBundle,
        issues: list[ValidationIssue],
    ) -> None:
        known = {s.signer_id for s in bundle.signers}
        for video in bundle.videos:
            if video.signer is None:
                continue
            if video.signer.signer_id not in known:
                issues.append(
                    ValidationIssue(
                        code="signer_inconsistency",
                        message=(
                            f"signer '{video.signer.signer_id}' on video not present "
                            "in bundle.signers"
                        ),
                        severity=ValidationSeverity.WARNING,
                        location=f"video:{video.video_id}",
                    )
                )
                known.add(video.signer.signer_id)

        signer_counts = Counter(s.signer_id for s in bundle.signers)
        for signer_id, count in signer_counts.items():
            if count > 1:
                issues.append(
                    ValidationIssue(
                        code="duplicate_id",
                        message=f"duplicate signer_id '{signer_id}'",
                        location=f"signer:{signer_id}",
                    )
                )

    def _check_references(
        self,
        bundle: AnnotationBundle,
        issues: list[ValidationIssue],
    ) -> None:
        for video in bundle.videos:
            if video.video.video_id != video.video_id:
                issues.append(
                    ValidationIssue(
                        code="broken_reference",
                        message=(
                            f"video.video_id '{video.video_id}' != "
                            f"video.video.video_id '{video.video.video_id}'"
                        ),
                        location=f"video:{video.video_id}",
                    )
                )
            if video.provenance.dataset != bundle.dataset.dataset_id:
                issues.append(
                    ValidationIssue(
                        code="broken_reference",
                        message=(
                            f"provenance.dataset '{video.provenance.dataset}' != "
                            f"bundle dataset_id '{bundle.dataset.dataset_id}'"
                        ),
                        severity=ValidationSeverity.WARNING,
                        location=f"video:{video.video_id}",
                    )
                )
            for gloss in video.glosses:
                self._gloss_ref(gloss, video, issues)

    def _gloss_ref(
        self,
        gloss: GlossAnnotation,
        video: VideoAnnotation,
        issues: list[ValidationIssue],
    ) -> None:
        if not gloss.gloss_id.strip():
            issues.append(
                ValidationIssue(
                    code="malformed_metadata",
                    message="empty gloss_id",
                    location=f"video:{video.video_id}",
                )
            )
