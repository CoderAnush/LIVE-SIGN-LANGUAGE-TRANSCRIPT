"""Phase 7 temporal sequence unit tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.features.models.feature_metadata import FeatureMetadata
from signverse.features.models.feature_vector import FeatureVector
from signverse.features.models.frame_features import FrameFeatures
from signverse.presentation.cli.main import app
from signverse.sequences.batching import SequenceBatcher
from signverse.sequences.builder import SequenceBuilder
from signverse.sequences.config import SequenceConfig
from signverse.sequences.exceptions import SequenceExportError
from signverse.sequences.exporter import SequenceExporter
from signverse.sequences.models.frame_sequence import FrameSequence
from signverse.sequences.padding import pad_matrix
from signverse.sequences.registry import SequenceRegistry
from signverse.sequences.types import PadMode, ValidationStatus, WindowMode
from signverse.sequences.validator import SequenceValidator

runner = CliRunner()


def _frames(n: int = 20, dim: int = 4, video_id: str = "v1") -> list[FrameFeatures]:
    names = [f"x{i}" for i in range(dim)]
    out: list[FrameFeatures] = []
    for t in range(n):
        out.append(
            FrameFeatures(
                vector=FeatureVector(
                    names=names,
                    values=[float(t + i) for i in range(dim)],
                ),
                metadata=FeatureMetadata(
                    frame_index=t,
                    video_id=video_id,
                    dimension=dim,
                ),
            )
        )
    return out


def test_padding_zero_right() -> None:
    values = [[1.0, 2.0], [3.0, 4.0]]
    padded, mask = pad_matrix(values, target_length=4, pad_mode=PadMode.RIGHT, pad_value=0.0)
    assert len(padded) == 4
    assert mask == [True, True, False, False]
    assert padded[2] == [0.0, 0.0]


def test_builder_fixed_and_sliding() -> None:
    frames = _frames(20)
    fixed = SequenceBuilder(
        SequenceConfig(window_mode=WindowMode.FIXED, window_size=8, stride=8)
    ).from_frames(frames)
    assert len(fixed) >= 2
    assert all(s.feature_dim() == 4 for s in fixed)

    sliding = SequenceBuilder(
        SequenceConfig(
            window_mode=WindowMode.SLIDING,
            window_size=8,
            stride=4,
            apply_padding=True,
        )
    ).from_frames(frames)
    assert len(sliding) > len(fixed)
    assert sliding[0].true_length <= 8
    assert sliding[0].length() >= sliding[0].true_length
    assert sliding[0].attention_mask


def test_builder_variable() -> None:
    frames = _frames(12)
    seqs = SequenceBuilder(
        SequenceConfig(window_mode=WindowMode.VARIABLE, apply_padding=False)
    ).from_frames(frames)
    assert len(seqs) == 1
    assert seqs[0].true_length == 12
    assert seqs[0].length() == 12


def test_validator_ordering() -> None:
    frames = _frames(5)
    stream = FrameSequence(frames=frames, frame_indices=[0, 1, 3, 2, 4])
    report = SequenceValidator().validate_frame_stream(stream)
    assert report.status is ValidationStatus.INVALID
    assert any(i.code == "invalid_ordering" for i in report.issues)

    good = SequenceBuilder(
        SequenceConfig(window_mode=WindowMode.VARIABLE, apply_padding=False)
    ).from_frames(_frames(5))
    assert SequenceValidator().validate(good[0]).error_count() == 0


def test_batching() -> None:
    frames = _frames(30)
    seqs = SequenceBuilder(
        SequenceConfig(window_mode=WindowMode.SLIDING, window_size=8, stride=8)
    ).from_frames(frames)
    batches = SequenceBatcher(SequenceConfig(batch_size=2, length_aware_batching=True)).batch(seqs)
    assert batches
    assert batches[0].batch_size <= 2
    assert batches[0].values  # materialized
    assert len(batches[0].values[0][0]) == 4


def test_registry_cache() -> None:
    reg = SequenceRegistry(
        SequenceConfig(
            window_mode=WindowMode.FIXED,
            window_size=5,
            cache_enabled=True,
        )
    )
    frames = _frames(15)
    a = reg.build(frames)
    b = reg.build(frames)
    assert len(a) == len(b)
    assert len(reg.cache.results) >= 1


def test_exporter(tmp_path: Path) -> None:
    seqs = SequenceBuilder(
        SequenceConfig(window_mode=WindowMode.VARIABLE, apply_padding=False)
    ).from_frames(_frames(6))
    exp = SequenceExporter()
    j = exp.export_json(seqs, tmp_path / "s.json")
    assert j.is_file()
    with pytest.raises(SequenceExportError):
        exp.export(seqs, tmp_path / "s.parquet", fmt="parquet")


def test_cli_sequences(tmp_path: Path) -> None:
    info = runner.invoke(app, ["sequences", "info"])
    assert info.exit_code == 0, info.stdout
    out = tmp_path / "seq.json"
    build = runner.invoke(
        app,
        [
            "sequences",
            "build",
            "-o",
            str(out),
            "--synthetic",
            "--n-frames",
            "24",
            "--window",
            "8",
            "--stride",
            "4",
            "--mode",
            "sliding",
        ],
    )
    assert build.exit_code == 0, build.stdout
    validate = runner.invoke(app, ["sequences", "validate", str(out)])
    assert validate.exit_code == 0, validate.stdout
    inspect = runner.invoke(app, ["sequences", "inspect", "--n-frames", "24"])
    assert inspect.exit_code == 0, inspect.stdout
    payload = json.loads(inspect.stdout)
    assert payload["sequence_count"] > 0
    assert payload["ml"] is False
    export = runner.invoke(
        app,
        ["sequences", "export", str(out), "-o", str(tmp_path / "out.json"), "-f", "json"],
    )
    assert export.exit_code == 0, export.stdout
