"""Sequence registry — single entry for temporal construction."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.features.models.frame_features import FrameFeatures
from signverse.sequences.batching import SequenceBatcher
from signverse.sequences.builder import SequenceBuilder
from signverse.sequences.cache import SequenceCache
from signverse.sequences.config import SequenceConfig
from signverse.sequences.exporter import SequenceExporter
from signverse.sequences.models.frame_sequence import FrameSequence
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_batch import SequenceBatch
from signverse.sequences.pipeline import SequencePipeline
from signverse.sequences.sampler import SequenceSampler
from signverse.sequences.validator import SequenceValidator


class SequenceRegistry:
    """Owns all temporal ops from FrameFeatures → TemporalSequence."""

    def __init__(
        self,
        config: SequenceConfig | None = None,
        *,
        cache: SequenceCache | None = None,
    ) -> None:
        self.config = config or SequenceConfig.load_default()
        self.cache = cache or SequenceCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        self.builder = SequenceBuilder(self.config)
        self.validator = SequenceValidator()
        self.sampler = SequenceSampler(
            self.config.sample_strategy,
            seed=self.config.sample_seed,
        )
        self.batcher = SequenceBatcher(self.config)
        self.pipeline = SequencePipeline(
            self.config,
            builder=self.builder,
            validator=self.validator,
            sampler=self.sampler,
            batcher=self.batcher,
        )
        self.exporter = SequenceExporter()

    def load_config(self, path: Path | str | None = None) -> SequenceConfig:
        if path is None:
            self.config = SequenceConfig.load_default()
        else:
            self.config = SequenceConfig.from_yaml(path)
        self.builder = SequenceBuilder(self.config)
        self.sampler = SequenceSampler(
            self.config.sample_strategy,
            seed=self.config.sample_seed,
        )
        self.batcher = SequenceBatcher(self.config)
        self.pipeline = SequencePipeline(
            self.config,
            builder=self.builder,
            validator=self.validator,
            sampler=self.sampler,
            batcher=self.batcher,
        )
        self.cache = SequenceCache(capacity=self.config.cache_capacity)
        self.cache.enabled = self.config.cache_enabled
        return self.config

    def build(
        self,
        frames: list[FrameFeatures] | FrameSequence,
        *,
        use_cache: bool = True,
    ) -> list[TemporalSequence]:
        stream = frames if isinstance(frames, FrameSequence) else FrameSequence(frames=frames)
        sig = (
            f"{self.config.window_mode}:{self.config.window_size}:"
            f"{self.config.stride}:{self.config.pad_to}"
        )
        key = self.cache.key(stream.video_id, stream.length(), sig)
        if use_cache:
            cached = self.cache.get(key)
            if cached is not None:
                return cached
        sequences = self.builder.build(stream)
        if use_cache:
            self.cache.put(key, sequences)
        return sequences

    def batch(self, sequences: list[TemporalSequence]) -> list[SequenceBatch]:
        return self.batcher.batch(sequences)

    def info(self) -> dict[str, Any]:
        return {
            "schema_version": self.config.schema_version,
            "config": self.config.to_public_dict(),
            "cache_enabled": self.cache.enabled,
            "cache_size": len(self.cache.results),
            "owns": [
                "windowing",
                "padding",
                "masking",
                "batching",
                "sampling",
                "validation",
                "export",
            ],
            "ml_models": False,
            "rnn": False,
            "lstm": False,
            "training": False,
        }
