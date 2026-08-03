"""Perception registry — extractor factories and configuration entrypoint."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.perception.cache import PerceptionCache
from signverse.perception.config import PerceptionConfig
from signverse.perception.discovery import PerceptionDiscovery
from signverse.perception.exceptions import PerceptionNotFoundError
from signverse.perception.extractors.batch_extractor import BatchExtractor
from signverse.perception.extractors.frame_extractor import FrameExtractor
from signverse.perception.extractors.landmark_extractor import LandmarkExtractor, PerceptionEngine
from signverse.perception.mediapipe.face import MediaPipeFaceEngine
from signverse.perception.mediapipe.hands import MediaPipeHandsEngine
from signverse.perception.mediapipe.holistic import MediaPipeHolisticEngine
from signverse.perception.mediapipe.pose import MediaPipePoseEngine
from signverse.perception.mediapipe.synthetic import SyntheticHolisticEngine
from signverse.perception.types import PerceptionBackendKind


class PerceptionRegistry:
    """Manage perception engines / extractors; isolate MediaPipe from consumers."""

    def __init__(
        self,
        config: PerceptionConfig | None = None,
        *,
        cache: PerceptionCache | None = None,
    ) -> None:
        self.config = config or PerceptionConfig.load_default()
        self.cache = cache or PerceptionCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        self.discovery = PerceptionDiscovery()

    def list_backends(self) -> list[str]:
        return self.discovery.available_backends()

    def get_config(self) -> PerceptionConfig:
        return self.config

    def load_config(self, path: Path | str | None = None) -> PerceptionConfig:
        if path is None:
            self.config = PerceptionConfig.load_default()
        else:
            self.config = PerceptionConfig.from_yaml(path)
        self.cache = PerceptionCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        return self.config

    def create_engine(
        self,
        backend: PerceptionBackendKind | str | None = None,
        *,
        config: PerceptionConfig | None = None,
    ) -> PerceptionEngine:
        cfg = config or self.config
        kind = PerceptionBackendKind(backend or cfg.backend)
        if kind is PerceptionBackendKind.SYNTHETIC:
            return SyntheticHolisticEngine(cfg)
        if kind is PerceptionBackendKind.MEDIAPIPE_HOLISTIC:
            return MediaPipeHolisticEngine(cfg)
        if kind is PerceptionBackendKind.MEDIAPIPE_HANDS:
            return MediaPipeHandsEngine(cfg)
        if kind is PerceptionBackendKind.MEDIAPIPE_POSE:
            return MediaPipePoseEngine(cfg)
        if kind is PerceptionBackendKind.MEDIAPIPE_FACE:
            return MediaPipeFaceEngine(cfg)
        raise PerceptionNotFoundError(str(kind))

    def create_extractor(
        self,
        backend: PerceptionBackendKind | str | None = None,
        *,
        config: PerceptionConfig | None = None,
    ) -> LandmarkExtractor:
        engine = self.create_engine(backend, config=config)
        return LandmarkExtractor(
            engine,
            config=config or self.config,
            frame_extractor=FrameExtractor(),
        )

    def create_batch_extractor(
        self,
        backend: PerceptionBackendKind | str | None = None,
        *,
        batch_size: int = 32,
        config: PerceptionConfig | None = None,
    ) -> BatchExtractor:
        return BatchExtractor(
            self.create_extractor(backend, config=config),
            batch_size=batch_size,
        )

    def info(self) -> dict[str, Any]:
        return self.discovery.describe(self.config)
