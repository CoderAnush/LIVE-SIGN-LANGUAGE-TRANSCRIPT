"""Geometry registry and configuration entrypoint."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.geometry.cache import GeometryCache
from signverse.geometry.config import GeometryConfig
from signverse.geometry.exporter import GeometryExporter
from signverse.geometry.geometry_engine import GeometryEngine
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.validator import GeometryValidator
from signverse.perception.models.holistic import HolisticLandmarks


class GeometryRegistry:
    """Own all skeletal mathematics consumed by later phases."""

    def __init__(
        self,
        config: GeometryConfig | None = None,
        *,
        cache: GeometryCache | None = None,
    ) -> None:
        self.config = config or GeometryConfig.load_default()
        self.cache = cache or GeometryCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        self.engine = GeometryEngine(self.config)
        self.validator = GeometryValidator()
        self.exporter = GeometryExporter()

    def load_config(self, path: Path | str | None = None) -> GeometryConfig:
        if path is None:
            self.config = GeometryConfig.load_default()
        else:
            self.config = GeometryConfig.from_yaml(path)
        self.engine = GeometryEngine(self.config)
        self.cache = GeometryCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        return self.config

    def compute(
        self,
        landmarks: HolisticLandmarks,
        *,
        use_cache: bool = True,
    ) -> SkeletonGeometry:
        meta = landmarks.metadata
        key = self.cache.key(
            meta.video_id if meta else None,
            meta.frame_index if meta else None,
        )
        if use_cache:
            cached = self.cache.get(key)
            if cached is not None:
                return cached
        result = self.engine.compute(landmarks)
        if use_cache:
            self.cache.put(key, result)
        return result

    def info(self) -> dict[str, Any]:
        return {
            "schema_version": self.config.schema_version,
            "config": self.config.to_public_dict(),
            "cache_enabled": self.cache.enabled,
            "cache_size": len(self.cache.results),
            "owns": [
                "angles",
                "vectors",
                "distances",
                "orientation",
                "handedness",
                "symmetry",
                "normalization",
            ],
        }
