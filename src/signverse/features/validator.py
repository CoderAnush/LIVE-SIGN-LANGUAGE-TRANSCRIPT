"""Validate feature vectors / frame features."""

from __future__ import annotations

import math

from pydantic import BaseModel, Field

from signverse.features.models.frame_features import FrameFeatures
from signverse.features.types import ValidationSeverity, ValidationStatus
from signverse.features.utils import utc_now


class ValidationIssue(BaseModel):
    code: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    location: str | None = None


class FeatureValidationReport(BaseModel):
    status: ValidationStatus
    issues: list[ValidationIssue] = Field(default_factory=list)
    checked_at: object = Field(default_factory=utc_now)

    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.ERROR)

    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity is ValidationSeverity.WARNING)

    def to_dict(self) -> dict[str, object]:
        return self.model_dump(mode="json")


class FeatureValidator:
    def validate(self, features: FrameFeatures) -> FeatureValidationReport:
        issues: list[ValidationIssue] = []
        vector = features.vector
        schema = features.feature_schema

        if not vector.names:
            issues.append(
                ValidationIssue(code="empty_vector", message="feature vector has no dimensions")
            )
        if len(vector.names) != len(vector.values):
            issues.append(
                ValidationIssue(
                    code="dimension_mismatch",
                    message="feature names/values length mismatch",
                )
            )
        if schema.features and len(schema.features) != len(vector.names):
            issues.append(
                ValidationIssue(
                    code="unexpected_dimensions",
                    message=(
                        f"schema dimension {len(schema.features)} "
                        f"!= vector dimension {len(vector.names)}"
                    ),
                )
            )
        seen: set[str] = set()
        for name in vector.names:
            if name in seen:
                issues.append(
                    ValidationIssue(
                        code="duplicate_feature",
                        message=f"duplicate feature name {name}",
                        location=name,
                    )
                )
            seen.add(name)
        for name, value in zip(vector.names, vector.values, strict=False):
            if math.isnan(value):
                issues.append(
                    ValidationIssue(code="nan_value", message=f"NaN in {name}", location=name)
                )
            elif math.isinf(value):
                issues.append(
                    ValidationIssue(code="inf_value", message=f"Inf in {name}", location=name)
                )
            spec = schema.by_name(name)
            if spec is not None:
                if spec.range_min is not None and value < spec.range_min - 1e-6:
                    issues.append(
                        ValidationIssue(
                            code="invalid_range",
                            message=f"{name}={value} < {spec.range_min}",
                            severity=ValidationSeverity.WARNING,
                            location=name,
                        )
                    )
                if spec.range_max is not None and value > spec.range_max + 1e-6:
                    issues.append(
                        ValidationIssue(
                            code="invalid_range",
                            message=f"{name}={value} > {spec.range_max}",
                            severity=ValidationSeverity.WARNING,
                            location=name,
                        )
                    )
        # Missing schema entries when schema empty is ok for raw extract.
        errors = sum(1 for i in issues if i.severity is ValidationSeverity.ERROR)
        warnings = sum(1 for i in issues if i.severity is ValidationSeverity.WARNING)
        if errors:
            status = ValidationStatus.INVALID
        elif warnings:
            status = ValidationStatus.WARNINGS
        else:
            status = ValidationStatus.VALID
        return FeatureValidationReport(status=status, issues=issues)
