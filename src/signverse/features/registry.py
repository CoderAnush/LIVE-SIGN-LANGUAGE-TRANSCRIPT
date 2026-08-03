"""Feature registry — owns extractors, schemas, pipelines, validators."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.features.cache import FeatureCache
from signverse.features.config import FeatureConfig
from signverse.features.exporter import FeatureExporter
from signverse.features.feature_engine import FeatureEngine
from signverse.features.feature_pipeline import FeaturePipeline
from signverse.features.models.frame_features import FrameFeatures
from signverse.features.validator import FeatureValidator
from signverse.geometry.models.geometry import SkeletonGeometry


class FeatureRegistry:
    """Single entry for static feature engineering from SkeletonGeometry."""

    def __init__(
        self,
        config: FeatureConfig | None = None,
        *,
        cache: FeatureCache | None = None,
    ) -> None:
        self.config = config or FeatureConfig.load_default()
        self.cache = cache or FeatureCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        self.engine = FeatureEngine(self.config)
        self.pipeline = FeaturePipeline(self.config, engine=self.engine)
        self.validator = FeatureValidator()
        self.exporter = FeatureExporter()

    def load_config(self, path: Path | str | None = None) -> FeatureConfig:
        if path is None:
            self.config = FeatureConfig.load_default()
        else:
            self.config = FeatureConfig.from_yaml(path)
        self.engine = FeatureEngine(self.config)
        self.pipeline = FeaturePipeline(self.config, engine=self.engine)
        self.cache = FeatureCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        return self.config

    def compute(
        self,
        skeleton: SkeletonGeometry,
        *,
        use_cache: bool = True,
    ) -> FrameFeatures:
        key = self.cache.key(skeleton.video_id, skeleton.frame_index)
        if use_cache:
            cached = self.cache.get(key)
            if cached is not None:
                return cached
        features = self.engine.compute(skeleton)
        if use_cache:
            self.cache.put(key, features)
        return features

    def info(self) -> dict[str, Any]:
        return {
            "schema_version": self.config.schema_version,
            "config": self.config.to_public_dict(),
            "cache_enabled": self.cache.enabled,
            "cache_size": len(self.cache.results),
            "owns": [
                "hand_features",
                "pose_features",
                "face_features",
                "body_features",
                "orientation_features",
                "normalization",
                "encoding",
                "validation",
            ],
            "temporal_features": False,
            "sequences": False,
        }
