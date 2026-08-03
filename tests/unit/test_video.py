"""Phase 3 video infrastructure unit tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.presentation.cli.main import app
from signverse.video.backends import FileProbeBackend, SyntheticBackend
from signverse.video.cache import VideoCache
from signverse.video.discovery import VideoDiscovery
from signverse.video.exceptions import VideoCacheError, VideoNotFoundError
from signverse.video.indexing import VideoIndexBuilder
from signverse.video.iterator import FrameIterator
from signverse.video.loader import VideoLoader
from signverse.video.metadata import MetadataExtractor
from signverse.video.models import FrameInfo, FrameRange, VideoFile, VideoMetadata
from signverse.video.reader import VideoReader
from signverse.video.registry import VideoRegistry
from signverse.video.sampler import FrameSampler
from signverse.video.stream import VideoStream
from signverse.video.transforms import IdentityTransform, compose
from signverse.video.types import SampleMode, StreamState, ValidationStatus
from signverse.video.validator import VideoValidator

runner = CliRunner()


def _touch_video(path: Path, payload: bytes = b"\x00\x00fake-video") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return path


@pytest.fixture
def sample_file(tmp_path: Path) -> Path:
    return _touch_video(tmp_path / "clip001.mp4")


@pytest.fixture
def synthetic_reader(sample_file: Path) -> VideoReader:
    backend = SyntheticBackend(
        video_id="clip001",
        frame_count=30,
        fps=10.0,
        width=128,
        height=72,
        path=sample_file,
    )
    return VideoReader(sample_file, video_id="clip001", backend=backend).open()


def test_reader_context_and_metadata(synthetic_reader: VideoReader) -> None:
    meta = synthetic_reader.metadata()
    assert meta.frame_count == 30
    assert meta.fps == 10.0
    assert meta.width == 128
    assert meta.aspect_ratio == pytest.approx(128 / 72)
    frames = list(synthetic_reader)
    assert len(frames) == 30
    assert frames[0].frame_index == 0
    synthetic_reader.close()
    assert not synthetic_reader.is_open


def test_reader_seek_and_random_access(synthetic_reader: VideoReader) -> None:
    frame = synthetic_reader.read_at(5)
    assert frame is not None
    assert frame.frame_index == 5
    assert frame.timestamp_sec == pytest.approx(0.5)
    synthetic_reader.seek(10)
    nxt = synthetic_reader.read()
    assert nxt is not None
    assert nxt.frame_index == 10
    batch = synthetic_reader.read_range(FrameRange(start_index=0, end_index=3))
    assert len(batch.frames) == 3


def test_frame_iterator(synthetic_reader: VideoReader) -> None:
    it = FrameIterator(synthetic_reader, start=0, end=10, step=2)
    idxs = [f.frame_index for f in it]
    assert idxs == [0, 2, 4, 6, 8]
    window = list(FrameIterator(synthetic_reader).window(3, 6))
    assert [f.frame_index for f in window] == [3, 4, 5]


def test_sampler_modes(synthetic_reader: VideoReader) -> None:
    every = FrameSampler(synthetic_reader, mode=SampleMode.EVERY_N, every_n=5)
    assert every.indices() == [0, 5, 10, 15, 20, 25]
    target = FrameSampler(synthetic_reader, mode=SampleMode.TARGET_FPS, target_fps=5)
    assert target.indices() == [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28]
    timed = FrameSampler(
        synthetic_reader, mode=SampleMode.TIME_INTERVAL, time_interval_sec=0.5
    )
    assert timed.indices() == [0, 5, 10, 15, 20, 25]
    det_a = FrameSampler(
        synthetic_reader, mode=SampleMode.DETERMINISTIC, max_samples=3, seed=7
    ).indices()
    det_b = FrameSampler(
        synthetic_reader, mode=SampleMode.DETERMINISTIC, max_samples=3, seed=7
    ).indices()
    assert det_a == det_b
    rnd = FrameSampler(
        synthetic_reader, mode=SampleMode.RANDOM, max_samples=5, seed=1
    ).indices()
    assert len(rnd) == 5
    refs = FrameSampler(synthetic_reader, mode=SampleMode.EVERY_N, every_n=10).references()
    assert refs[0].frame_index == 0


def test_stream_controls(synthetic_reader: VideoReader) -> None:
    stream = VideoStream(synthetic_reader)
    stream.play()
    assert stream.state is StreamState.PLAYING
    first = stream.next_frame()
    assert first is not None
    stream.pause()
    assert stream.next_frame() is None
    stream.resume()
    second = stream.next_frame()
    assert second is not None
    stream.seek(0)
    assert stream.position == 0
    collected = list(stream.frames())
    assert len(collected) > 0
    stream.stop()
    assert stream.state is StreamState.STOPPED
    stream.close()
    assert stream.state is StreamState.CLOSED


def test_registry_loader_cache(sample_file: Path, tmp_path: Path) -> None:
    registry = VideoRegistry(prefer_pyav=False)
    video = registry.register_path(
        sample_file, video_id="v1", dataset_id="wlasl", probe=False
    )
    assert video.video_id == "v1"
    assert registry.is_registered("v1")
    backend = registry.attach_synthetic("v1", frame_count=12, fps=6)
    assert isinstance(backend, SyntheticBackend)
    meta = registry.metadata("v1")
    assert meta.frame_count == 12
    # cache hit
    meta2 = registry.metadata("v1")
    assert meta2.frame_count == 12
    loader = VideoLoader(registry)
    reader = loader.load("v1")
    assert len(list(reader)) == 12
    reader.close()
    with pytest.raises(VideoNotFoundError):
        registry.get("missing")
    index = registry.build_index(probe=True)
    assert "v1" in index.ids()
    assert registry.index().by_dataset("wlasl")


def test_discovery_scan(tmp_path: Path) -> None:
    root = tmp_path / "raw" / "demo"
    _touch_video(root / "a" / "one.mp4")
    _touch_video(root / "two.avi")
    (root / "notes.txt").write_text("ignore", encoding="utf-8")
    discovery = VideoDiscovery()
    found = discovery.scan_directory(root, dataset_id="demo")
    assert {v.video_id for v in found} == {"one", "two"}


def test_validator_zero_byte_and_ok(tmp_path: Path, sample_file: Path) -> None:
    validator = VideoValidator(extractor=MetadataExtractor(prefer_pyav=False))
    empty = _touch_video(tmp_path / "empty.mp4", b"")
    bad = validator.validate_path(empty)
    assert bad.status is ValidationStatus.INVALID
    assert any(i.code == "zero_byte" for i in bad.issues)

    backend = SyntheticBackend(video_id="clip001", frame_count=5, path=sample_file)
    # mark structure via FileProbe for size>0 file
    probe = FileProbeBackend(video_id="clip001")
    probe.open(sample_file)
    probe.declare_structure(frame_count=5, fps=25)
    meta = probe.probe()
    assert meta.size_bytes and meta.size_bytes > 0
    probe.close()

    ok = validator.validate_path(sample_file, video_id="clip001")
    # file_probe or unreadable without av is still readable via file probe
    assert ok.metadata is not None
    assert ok.error_count() == 0 or ok.status in {
        ValidationStatus.VALID,
        ValidationStatus.WARNINGS,
    }
    del backend


def test_validator_duplicates_and_missing_annotation(sample_file: Path) -> None:
    validator = VideoValidator(extractor=MetadataExtractor(prefer_pyav=False))
    videos = [
        VideoFile(video_id="dup", path=str(sample_file)),
        VideoFile(video_id="dup", path=str(sample_file)),
    ]
    reports = validator.validate_many(videos, annotation_ids={"other"})
    codes = {i.code for r in reports for i in r.issues}
    assert "duplicate_id" in codes
    assert "duplicate_path" in codes
    assert "missing_annotation" in codes


def test_index_lookups() -> None:
    builder = VideoIndexBuilder()
    meta = VideoMetadata(
        video_id="a",
        path="/x/a.mp4",
        duration_sec=3.0,
        fps=30,
        frame_count=90,
        dataset_id="wlasl",
    )
    builder.add_from_metadata(
        meta, dataset_id="wlasl", split="train", signer_id="s1", class_label="BOOK"
    )
    builder.add_from_metadata(
        VideoMetadata(
            video_id="b",
            path="/x/b.mp4",
            duration_sec=10.0,
            dataset_id="wlasl",
        ),
        dataset_id="wlasl",
        split="test",
        signer_id="s2",
        class_label="HOUSE",
    )
    assert builder.by_id("a") is not None
    assert len(builder.by_split("train")) == 1
    assert len(builder.by_signer("s1")) == 1
    assert len(builder.by_class("BOOK")) == 1
    assert len(builder.by_duration(min_sec=5)) == 1
    assert len(builder.by_metadata(split="test")) == 1


def test_cache_lru_and_frame_stub() -> None:
    cache = VideoCache(metadata_capacity=2)
    m1 = VideoMetadata(video_id="1", path="1.mp4")
    m2 = VideoMetadata(video_id="2", path="2.mp4")
    m3 = VideoMetadata(video_id="3", path="3.mp4")
    cache.put_metadata("1", m1)
    cache.put_metadata("2", m2)
    cache.put_metadata("3", m3)
    assert cache.get_metadata("1") is None
    assert cache.get_metadata("3") is not None
    with pytest.raises(VideoCacheError):
        cache.frames.put("1", 0, object())


def test_transforms() -> None:
    frame = FrameInfo(frame_index=0, video_id="v")
    pipe = compose(IdentityTransform(), IdentityTransform())
    assert pipe(frame).frame_index == 0


def test_cli_video_list_sample_metadata(sample_file: Path) -> None:
    result = runner.invoke(app, ["video", "list"])
    assert result.exit_code == 0

    meta = runner.invoke(
        app,
        [
            "video",
            "metadata",
            str(sample_file),
            "--synthetic-frames",
            "8",
        ],
    )
    assert meta.exit_code == 0, meta.stdout
    payload = json.loads(meta.stdout)
    assert payload["frame_count"] == 8

    inspect = runner.invoke(
        app,
        [
            "video",
            "inspect",
            str(sample_file),
            "--frames",
            "3",
            "--synthetic-frames",
            "10",
        ],
    )
    assert inspect.exit_code == 0, inspect.stdout
    inspected = json.loads(inspect.stdout)
    assert len(inspected["frames"]) == 3

    sample = runner.invoke(
        app,
        [
            "video",
            "sample",
            str(sample_file),
            "--mode",
            "every_n",
            "--every-n",
            "2",
            "--max",
            "4",
            "--synthetic-frames",
            "20",
        ],
    )
    assert sample.exit_code == 0, sample.stdout
    sampled = json.loads(sample.stdout)
    assert sampled["indices"] == [0, 2, 4, 6]

    validate = runner.invoke(app, ["video", "validate", "--path", str(sample_file)])
    assert validate.exit_code == 0, validate.stdout


def test_cli_video_info_register(sample_file: Path) -> None:
    result = runner.invoke(
        app,
        ["video", "info", "cli_vid", "--path", str(sample_file)],
    )
    assert result.exit_code == 0, result.stdout
    data = json.loads(result.stdout)
    assert data["video"]["video_id"] == "cli_vid"
