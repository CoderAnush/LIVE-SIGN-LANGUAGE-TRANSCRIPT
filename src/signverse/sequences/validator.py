"""Validate TemporalSequence / FrameSequence / SequenceBatch."""

from __future__ import annotations

from pydantic import BaseModel, Field

from signverse.sequences.models.frame_sequence import FrameSequence
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_batch import SequenceBatch
from signverse.sequences.types import ValidationSeverity, ValidationStatus
from signverse.sequences.utils import utc_now


class ValidationIssue(BaseModel):
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


class SequenceValidationReport(BaseModel):
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    checked_at: object = Field(default_factory=utc_now)

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, object]:
        return self.model_dump(mode="json")


class SequenceValidator:
    def validate_frame_stream(self, stream: FrameSequence) -> SequenceValidationReport:
        issues: list[ValidationIssue] = []
        if stream.length() == 0:
            issues.append(ValidationIssue(code="empty_stream", message="frame stream is empty"))
            return self._report(issues)

        # Duplicate frames
        seen: set[int] = set()
        for idx in stream.frame_indices:
            if idx in seen:
                issues.append(
                    ValidationIssue(
                        code="duplicate_frame",
                        message=f"duplicate frame_index {idx}",
                        location=str(idx),
                    )
                )
            seen.add(idx)

        # Ordering
        for a, b in zip(stream.frame_indices, stream.frame_indices[1:], strict=False):
            if b < a:
                issues.append(
                    ValidationIssue(
                        code="invalid_ordering",
                        message=f"frame index order break {a} -> {b}",
                    )
                )
                break

        # Timestamps monotonic when present
        stamps: list[float] = [t for t in stream.timestamps if t is not None]
        for ta, tb in zip(stamps, stamps[1:], strict=False):
            if tb < ta:
                issues.append(
                    ValidationIssue(
                        code="broken_timestamp",
                        message=f"timestamp regression {ta} -> {tb}",
                    )
                )
                break

        # Missing feature dimensions
        dims = {f.vector.dimension() for f in stream.frames}
        if 0 in dims:
            issues.append(
                ValidationIssue(code="missing_frames", message="zero-dim feature vector present")
            )
        if len(dims) > 1:
            issues.append(
                ValidationIssue(
                    code="dimension_mismatch",
                    message=f"inconsistent feature dims {sorted(dims)}",
                )
            )
        return self._report(issues)

    def validate(self, sequence: TemporalSequence) -> SequenceValidationReport:
        issues: list[ValidationIssue] = []
        if sequence.length() == 0:
            issues.append(
                ValidationIssue(code="empty_sequence", message="sequence has zero timesteps")
            )
        if sequence.true_length <= 0 and sequence.length() > 0:
            issues.append(
                ValidationIssue(
                    code="invalid_length",
                    message="true_length must be positive for non-empty sequences",
                )
            )
        if sequence.true_length > sequence.length():
            issues.append(
                ValidationIssue(
                    code="invalid_length",
                    message=(
                        f"true_length {sequence.true_length} > padded length {sequence.length()}"
                    ),
                )
            )
        if sequence.values:
            d0 = len(sequence.values[0])
            if any(len(row) != d0 for row in sequence.values):
                issues.append(
                    ValidationIssue(
                        code="unexpected_dimensions",
                        message="ragged feature rows",
                    )
                )
            if sequence.feature_names and len(sequence.feature_names) != d0:
                issues.append(
                    ValidationIssue(
                        code="unexpected_dimensions",
                        message="feature_names vs values dim mismatch",
                    )
                )
        if sequence.padding_mask and len(sequence.padding_mask) != sequence.length():
            issues.append(
                ValidationIssue(
                    code="mask_length",
                    message="padding_mask length mismatch",
                )
            )
        if sequence.padding_mask and sequence.true_length != sum(
            1 for m in sequence.padding_mask if m
        ):
            issues.append(
                ValidationIssue(
                    code="mask_true_length",
                    message="true_length does not match padding_mask sum",
                    severity=ValidationSeverity.WARNING,
                )
            )
        # Frame index uniqueness among real positions
        if sequence.frame_indices and sequence.padding_mask:
            real_idx = [
                idx
                for idx, keep in zip(sequence.frame_indices, sequence.padding_mask, strict=False)
                if keep and idx >= 0
            ]
            if len(real_idx) != len(set(real_idx)):
                issues.append(
                    ValidationIssue(
                        code="duplicate_frame",
                        message="duplicate frame indices in sequence",
                    )
                )
        return self._report(issues)

    def validate_batch(self, batch: SequenceBatch) -> SequenceValidationReport:
        issues: list[ValidationIssue] = []
        if batch.batch_size == 0:
            issues.append(ValidationIssue(code="empty_batch", message="batch is empty"))
        dims = {s.feature_dim() for s in batch.sequences}
        if len(dims) > 1:
            issues.append(
                ValidationIssue(
                    code="unexpected_dimensions",
                    message=f"batch feature dims disagree {dims}",
                )
            )
        for seq in batch.sequences:
            sub = self.validate(seq)
            issues.extend(sub.issues)
        return self._report(issues)

    def _report(self, issues: list[ValidationIssue]) -> SequenceValidationReport:
        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            status = ValidationStatus.INVALID
        elif warnings:
            status = ValidationStatus.WARNINGS
        else:
            status = ValidationStatus.VALID
        return SequenceValidationReport(status=status, issues=issues)
