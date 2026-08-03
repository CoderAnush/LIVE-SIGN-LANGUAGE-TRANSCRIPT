"""Validate canonical landmark structures (no feature math)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from signverse.perception.constants import (
    FACE_LANDMARK_COUNT,
    HAND_LANDMARK_COUNT,
    POSE_LANDMARK_COUNT,
)
from signverse.perception.models.extraction_result import ExtractionResult
from signverse.perception.models.frame_result import FrameLandmarks
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import Landmark, LandmarkList
from signverse.perception.types import ValidationSeverity, ValidationStatus
from signverse.perception.utils import utc_now


class ValidationIssue(BaseModel):
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


class PerceptionValidationReport(BaseModel):
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    frame_count: int = 0
    checked_at: object = Field(default_factory=utc_now)

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, object]:
        return self.model_dump(mode="json")


class LandmarkValidator:
    """Structural landmark validation only."""

    def validate_result(self, result: ExtractionResult) -> PerceptionValidationReport:
        issues: list[ValidationIssue] = []
        if not result.frames:
            issues.append(
                ValidationIssue(
                    code="empty_result",
                    message="extraction result contains no frames",
                )
            )
        for frame in result.frames:
            issues.extend(self._validate_frame(frame))
        return self._report(issues, frame_count=len(result.frames))

    def validate_frame(self, frame: FrameLandmarks) -> PerceptionValidationReport:
        issues = self._validate_frame(frame)
        return self._report(issues, frame_count=1)

    def validate_holistic(
        self,
        landmarks: HolisticLandmarks,
        *,
        location: str = "frame",
    ) -> PerceptionValidationReport:
        issues = self._validate_holistic(landmarks, location=location)
        return self._report(issues, frame_count=1)

    def _validate_frame(self, frame: FrameLandmarks) -> list[ValidationIssue]:
        loc = f"frame:{frame.frame.frame_index}"
        issues = self._validate_holistic(frame.landmarks, location=loc)
        if frame.frame.width <= 0 or frame.frame.height <= 0:
            issues.append(
                ValidationIssue(
                    code="invalid_frame_geometry",
                    message="frame width/height must be positive",
                    location=loc,
                )
            )
        return issues

    def _validate_holistic(
        self,
        landmarks: HolisticLandmarks,
        *,
        location: str,
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        if not landmarks.any_hand_detected:
            issues.append(
                ValidationIssue(
                    code="missing_hands",
                    message="neither left nor right hand detected",
                    severity=ValidationSeverity.WARNING,
                    location=location,
                )
            )
        if landmarks.pose.detected:
            issues.extend(
                self._check_list(
                    landmarks.pose.landmarks,
                    expected=POSE_LANDMARK_COUNT,
                    location=f"{location}:pose",
                    require_full=False,
                )
            )
        if landmarks.face.detected:
            issues.extend(
                self._check_list(
                    landmarks.face.landmarks,
                    expected=FACE_LANDMARK_COUNT,
                    location=f"{location}:face",
                    require_full=False,
                )
            )
        if landmarks.left_hand.detected:
            issues.extend(
                self._check_list(
                    landmarks.left_hand.landmarks,
                    expected=HAND_LANDMARK_COUNT,
                    location=f"{location}:left_hand",
                    require_full=True,
                )
            )
            conf = landmarks.left_hand.confidence
            if conf is not None and not 0.0 <= conf <= 1.0:
                issues.append(
                    ValidationIssue(
                        code="invalid_confidence",
                        message=f"left hand confidence out of range: {conf}",
                        location=location,
                    )
                )
        if landmarks.right_hand.detected:
            issues.extend(
                self._check_list(
                    landmarks.right_hand.landmarks,
                    expected=HAND_LANDMARK_COUNT,
                    location=f"{location}:right_hand",
                    require_full=True,
                )
            )
        return issues

    def _check_list(
        self,
        landmarks: LandmarkList,
        *,
        expected: int,
        location: str,
        require_full: bool,
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        if require_full and len(landmarks) != expected:
            issues.append(
                ValidationIssue(
                    code="malformed_landmarks",
                    message=f"expected {expected} landmarks, got {len(landmarks)}",
                    location=location,
                )
            )
        if landmarks.expected_count is not None and landmarks.expected_count != expected:
            issues.append(
                ValidationIssue(
                    code="frame_inconsistency",
                    message=(
                        f"expected_count={landmarks.expected_count} "
                        f"does not match channel expectation {expected}"
                    ),
                    severity=ValidationSeverity.WARNING,
                    location=location,
                )
            )
        indices: set[int] = set()
        for lm in landmarks.landmarks:
            issues.extend(self._check_landmark(lm, location=location))
            if lm.index in indices:
                issues.append(
                    ValidationIssue(
                        code="duplicate_landmark",
                        message=f"duplicate landmark index {lm.index}",
                        location=location,
                    )
                )
            indices.add(lm.index)
        return issues

    def _check_landmark(self, lm: Landmark, *, location: str) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for name, value in (("x", lm.x), ("y", lm.y)):
            # MediaPipe normalized coords can slightly leave [0,1]; allow soft range.
            if value < -0.5 or value > 1.5:
                issues.append(
                    ValidationIssue(
                        code="invalid_coordinates",
                        message=f"{name}={value} outside accepted range",
                        location=f"{location}:{lm.index}",
                    )
                )
        if lm.visibility is not None and not 0.0 <= lm.visibility <= 1.0:
            issues.append(
                ValidationIssue(
                    code="invalid_visibility",
                    message=f"visibility={lm.visibility}",
                    location=f"{location}:{lm.index}",
                )
            )
        if lm.presence is not None and not 0.0 <= lm.presence <= 1.0:
            issues.append(
                ValidationIssue(
                    code="invalid_presence",
                    message=f"presence={lm.presence}",
                    location=f"{location}:{lm.index}",
                )
            )
        return issues

    def _report(
        self,
        issues: list[ValidationIssue],
        *,
        frame_count: int,
    ) -> PerceptionValidationReport:
        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            status = ValidationStatus.INVALID
        elif warnings:
            status = ValidationStatus.WARNINGS
        else:
            status = ValidationStatus.VALID
        return PerceptionValidationReport(
            status=status,
            issues=issues,
            frame_count=frame_count,
        )
