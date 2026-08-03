"""Sequence builder: FrameFeatures stream → TemporalSequence list."""

from __future__ import annotations

from signverse.features.models.frame_features import FrameFeatures
from signverse.sequences.config import SequenceConfig
from signverse.sequences.exceptions import SequenceBuildError
from signverse.sequences.masking import attention_mask_from_padding, sequence_mask_from_padding
from signverse.sequences.models.frame_sequence import FrameSequence
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.temporal_metadata import TemporalMetadata
from signverse.sequences.padding import pad_matrix, pad_sequence_fields, resolve_pad_value
from signverse.sequences.statistics import compute_sequence_statistics
from signverse.sequences.types import WindowMode
from signverse.sequences.utils import make_sequence_id


class SequenceBuilder:
    """Owns temporal windowing. No models."""

    def __init__(self, config: SequenceConfig | None = None) -> None:
        self.config = config or SequenceConfig()

    def from_frames(self, frames: list[FrameFeatures]) -> list[TemporalSequence]:
        return self.build(FrameSequence(frames=frames))

    def build(self, frame_sequence: FrameSequence) -> list[TemporalSequence]:
        cfg = self.config
        n = frame_sequence.length()
        if n == 0:
            raise SequenceBuildError("cannot build sequences from empty FrameSequence")
        self._check_dimensions(frame_sequence)
        windows = self._window_ranges(n)
        results: list[TemporalSequence] = []
        for ordinal, (start, end) in enumerate(windows):
            if end - start < cfg.min_length:
                continue
            results.append(self._slice_to_sequence(frame_sequence, start, end, ordinal))
        if not results and cfg.drop_incomplete:
            return []
        if not results:
            # Fallback: one variable-length sequence if windows empty
            if n >= cfg.min_length:
                results.append(self._slice_to_sequence(frame_sequence, 0, n, 0))
            else:
                raise SequenceBuildError(
                    f"no windows produced (n={n}, min_length={cfg.min_length})"
                )
        return results

    def _check_dimensions(self, frame_sequence: FrameSequence) -> None:
        dims = {f.vector.dimension() for f in frame_sequence.frames}
        if len(dims) != 1:
            raise SequenceBuildError(f"inconsistent feature dimensions in stream: {dims}")
        names = frame_sequence.frames[0].vector.names
        for i, frame in enumerate(frame_sequence.frames):
            if frame.vector.names != names:
                raise SequenceBuildError(f"feature name order differs at frame {i}")

    def _window_ranges(self, n: int) -> list[tuple[int, int]]:
        cfg = self.config
        mode = cfg.window_mode
        w = cfg.window_size
        stride = cfg.stride

        if mode is WindowMode.VARIABLE:
            return [(0, n)]

        if mode is WindowMode.FIXED:
            # Non-overlapping chunks of exactly window_size (pad later if short)
            ranges: list[tuple[int, int]] = []
            if cfg.drop_incomplete:
                for start in range(0, n - w + 1, w):
                    ranges.append((start, start + w))
            else:
                for start in range(0, n, w):
                    end = min(start + w, n)
                    ranges.append((start, end))
            return ranges

        # Sliding / overlapping when stride < window_size
        ranges = []
        start = 0
        while start < n:
            end = min(start + w, n)
            if end - start < cfg.min_length and cfg.drop_incomplete:
                break
            ranges.append((start, end))
            if end >= n:
                break
            start += stride
            if start >= n:
                break
        return ranges

    def _slice_to_sequence(
        self,
        frame_sequence: FrameSequence,
        start: int,
        end: int,
        ordinal: int,
    ) -> TemporalSequence:
        cfg = self.config
        frames = frame_sequence.frames[start:end]
        true_length = len(frames)
        names = list(frames[0].vector.names) if frames else []
        values = [list(f.vector.values) for f in frames]
        indices = list(frame_sequence.frame_indices[start:end])
        stamps = list(frame_sequence.timestamps[start:end])
        feature_dim = len(names)

        target = true_length
        if cfg.apply_padding:
            if cfg.pad_to is not None:
                target = cfg.pad_to
            elif cfg.window_mode is not WindowMode.VARIABLE:
                target = max(true_length, cfg.window_size)
            if cfg.max_length is not None:
                target = min(target, cfg.max_length)
            # For variable, optionally pad to max_length
            if cfg.window_mode is WindowMode.VARIABLE and cfg.pad_to is not None:
                target = cfg.pad_to

        pad_value = resolve_pad_value(cfg)
        if cfg.apply_padding and target > true_length:
            values, padding_mask = pad_matrix(
                values,
                target_length=target,
                pad_mode=cfg.pad_mode,
                pad_value=pad_value,
            )
            indices, stamps = pad_sequence_fields(
                indices,
                stamps,
                true_length=true_length,
                target_length=target,
                pad_mode=cfg.pad_mode,
            )
        elif cfg.apply_padding and target < true_length:
            values = values[:target]
            true_length = target
            padding_mask = [True] * target
            indices = indices[:target]
            stamps = stamps[:target]
        else:
            padding_mask = [True] * true_length

        if not cfg.generate_masks:
            attention: list[float] = []
            sequence_mask: list[bool] = []
        else:
            attention = attention_mask_from_padding(padding_mask)
            sequence_mask = sequence_mask_from_padding(padding_mask)

        video_id = frame_sequence.video_id
        seq_id = make_sequence_id(
            video_id,
            indices[0] if indices and indices[0] >= 0 else start,
            end - 1,
            ordinal=ordinal,
        )
        feature_schema_version = frames[0].schema_version if frames else None
        metadata = TemporalMetadata(
            sequence_id=seq_id,
            video_id=video_id,
            start_frame=start,
            end_frame=end - 1,
            true_length=true_length if true_length <= len(padding_mask) else len(padding_mask),
            # true_length should be real frames before pad
            padded_length=len(values),
            feature_dim=feature_dim,
            window_mode=cfg.window_mode,
            stride=cfg.stride,
            window_size=cfg.window_size,
            pad_mode=cfg.pad_mode,
            feature_schema_version=feature_schema_version,
        )
        # Correct true_length: count True in padding_mask
        true_len = sum(1 for m in padding_mask if m) if padding_mask else len(values)
        metadata.true_length = true_len

        stats = compute_sequence_statistics(values, true_length=true_len, padding_mask=padding_mask)
        return TemporalSequence(
            sequence_id=seq_id,
            values=values,
            feature_names=names,
            frame_indices=indices,
            timestamps=stamps,
            padding_mask=padding_mask if cfg.generate_masks else [],
            attention_mask=attention,
            sequence_mask=sequence_mask,
            true_length=true_len,
            metadata=metadata,
            statistics=stats,
        )
