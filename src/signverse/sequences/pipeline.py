"""Sequence pipeline orchestration."""

from __future__ import annotations

from signverse.features.models.frame_features import FrameFeatures
from signverse.sequences.batching import SequenceBatcher
from signverse.sequences.builder import SequenceBuilder
from signverse.sequences.config import SequenceConfig
from signverse.sequences.models.frame_sequence import FrameSequence
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_batch import SequenceBatch
from signverse.sequences.sampler import SequenceSampler
from signverse.sequences.validator import SequenceValidationReport, SequenceValidator


class SequencePipeline:
    """FrameFeatures list → TemporalSequence → optional batches."""

    def __init__(
        self,
        config: SequenceConfig | None = None,
        *,
        builder: SequenceBuilder | None = None,
        validator: SequenceValidator | None = None,
        sampler: SequenceSampler | None = None,
        batcher: SequenceBatcher | None = None,
    ) -> None:
        self.config = config or SequenceConfig()
        self.builder = builder or SequenceBuilder(self.config)
        self.validator = validator or SequenceValidator()
        self.sampler = sampler or SequenceSampler(
            self.config.sample_strategy,
            seed=self.config.sample_seed,
        )
        self.batcher = batcher or SequenceBatcher(self.config)

    def run(
        self,
        frames: list[FrameFeatures] | FrameSequence,
        *,
        validate: bool = True,
        sample: bool = True,
        batch: bool = False,
    ) -> tuple[
        list[TemporalSequence],
        list[SequenceBatch] | None,
        SequenceValidationReport | None,
    ]:
        stream = frames if isinstance(frames, FrameSequence) else FrameSequence(frames=frames)
        stream_report = self.validator.validate_frame_stream(stream) if validate else None
        sequences = self.builder.build(stream)
        if sample:
            sequences = self.sampler.sample(sequences)
        reports: list[SequenceValidationReport] = []
        if validate:
            if stream_report is not None:
                reports.append(stream_report)
            for seq in sequences:
                reports.append(self.validator.validate(seq))
        merged = self._merge_reports(reports) if reports else None
        batches = self.batcher.batch(sequences) if batch else None
        return sequences, batches, merged

    def _merge_reports(self, reports: list[SequenceValidationReport]) -> SequenceValidationReport:
        issues = []
        for r in reports:
            issues.extend(r.issues)
        return self.validator._report(issues)
