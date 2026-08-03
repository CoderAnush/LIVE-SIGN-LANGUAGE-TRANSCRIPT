"""Feature pipeline orchestration."""

from __future__ import annotations

from signverse.features.config import FeatureConfig
from signverse.features.feature_engine import FeatureEngine
from signverse.features.models.frame_features import FrameFeatures
from signverse.features.validator import FeatureValidationReport, FeatureValidator
from signverse.geometry.models.geometry import SkeletonGeometry


class FeaturePipeline:
    """Geometry → features → validation (static frame path)."""

    def __init__(
        self,
        config: FeatureConfig | None = None,
        *,
        engine: FeatureEngine | None = None,
        validator: FeatureValidator | None = None,
    ) -> None:
        self.config = config or FeatureConfig()
        self.engine = engine or FeatureEngine(self.config)
        self.validator = validator or FeatureValidator()

    def run(
        self,
        skeleton: SkeletonGeometry,
        *,
        validate: bool = True,
    ) -> tuple[FrameFeatures, FeatureValidationReport | None]:
        features = self.engine.compute(skeleton)
        report = self.validator.validate(features) if validate else None
        return features, report
