"""Validate SkeletonGeometry results."""

from __future__ import annotations

import math

from pydantic import BaseModel, Field

from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.models.joints import BoneVector, JointAngle
from signverse.geometry.types import ValidationSeverity, ValidationStatus
from signverse.geometry.utils import is_finite_number, utc_now


class ValidationIssue(BaseModel):
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


class GeometryValidationReport(BaseModel):
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    checked_at: object = Field(default_factory=utc_now)

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, object]:
        return self.model_dump(mode="json")


class GeometryValidator:
    def validate(self, skeleton: SkeletonGeometry) -> GeometryValidationReport:
        issues: list[ValidationIssue] = []
        if (
            not skeleton.left_hand.detected
            and not skeleton.right_hand.detected
            and not skeleton.pose.detected
            and not skeleton.face.detected
        ):
            issues.append(
                ValidationIssue(
                    code="missing_joints",
                    message="no hand, pose, or face geometry present",
                )
            )
        for label, hand in (
            ("left_hand", skeleton.left_hand),
            ("right_hand", skeleton.right_hand),
        ):
            if hand.detected:
                issues.extend(self._check_angles(hand.angles, location=label))
                issues.extend(self._check_bones(hand.bones, location=label))
        if skeleton.pose.detected:
            issues.extend(self._check_angles(skeleton.pose.angles, location="pose"))
            issues.extend(self._check_bones(skeleton.pose.bones, location="pose"))
        status = self._status(issues)
        return GeometryValidationReport(status=status, issues=issues)

    def _check_angles(
        self,
        angles: list[JointAngle],
        *,
        location: str,
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for angle in angles:
            if not is_finite_number(angle.radians) or not is_finite_number(angle.degrees):
                issues.append(
                    ValidationIssue(
                        code="nan_or_inf",
                        message=f"non-finite angle {angle.name}",
                        location=location,
                    )
                )
                continue
            if angle.radians is not None and (angle.radians < 0 or angle.radians > math.pi + 1e-3):
                issues.append(
                    ValidationIssue(
                        code="impossible_angle",
                        message=f"angle {angle.name} radians={angle.radians}",
                        location=location,
                    )
                )
            if angle.degrees is not None and (angle.degrees < -1 or angle.degrees > 181):
                issues.append(
                    ValidationIssue(
                        code="out_of_range",
                        message=f"angle {angle.name} degrees={angle.degrees}",
                        location=location,
                    )
                )
        return issues

    def _check_bones(
        self,
        bones: list[BoneVector],
        *,
        location: str,
    ) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []
        for bone in bones:
            comps = [bone.dx, bone.dy, bone.dz, bone.length, bone.unit_x, bone.unit_y, bone.unit_z]
            if any(v is not None and not is_finite_number(v) for v in comps):
                issues.append(
                    ValidationIssue(
                        code="nan_or_inf",
                        message=f"non-finite bone vector {bone.name}",
                        location=location,
                    )
                )
            if bone.length is not None and bone.length < 0:
                issues.append(
                    ValidationIssue(
                        code="invalid_vector",
                        message=f"negative length for {bone.name}",
                        location=location,
                    )
                )
            if bone.length is not None and bone.length == 0:
                issues.append(
                    ValidationIssue(
                        code="degenerate_geometry",
                        message=f"zero-length bone {bone.name}",
                        severity=ValidationSeverity.WARNING,
                        location=location,
                    )
                )
        return issues

    def _status(self, issues: list[ValidationIssue]) -> ValidationStatus:
        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            return ValidationStatus.INVALID
        if warnings:
            return ValidationStatus.WARNINGS
        return ValidationStatus.VALID
