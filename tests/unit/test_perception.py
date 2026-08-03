"""Phase 4 perception unit tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.perception.cache import PerceptionCache
from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionCacheError, PerceptionExportError
from signverse.perception.exporter import LandmarkExporter
from signverse.perception.extractors.batch_extractor import BatchExtractor
from signverse.perception.extractors.frame_extractor import FrameExtractor
from signverse.perception.mediapipe.converters import convert_pose_landmarks
from signverse.perception.mediapipe.synthetic import SyntheticHolisticEngine
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.landmark import Landmark, LandmarkList
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import PerceptionBackendKind, ValidationStatus
from signverse.perception.validator import LandmarkValidator
from signverse.presentation.cli.main import app
from signverse.video.backends import SyntheticBackend
from signverse.video.reader import VideoReader

runner = CliRunner()


class _FakeLM:
    def __init__(self, x: float, y: float, z: float = 0.0, visibility: float = 0.8) -> None:
        self.x = x
        self.y = y
        self.z = z
        self.visibility = visibility


def test_config_from_yaml() -> None:
    cfg = PerceptionConfig.load_default()
    assert cfg.schema_version
    assert 0.0 <= cfg.min_detection_confidence <= 1.0


def test_synthetic_extraction() -> None:
    registry = PerceptionRegistry(
        PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC)
    )
    extractor = registry.create_extractor("synthetic")
    frame = PerceptionFrame(frame_index=0, video_id="t", width=64, height=64)
    with extractor:
        fl = extractor.extract_frame(frame, None)
    assert fl.landmarks.pose.detected
    assert fl.landmarks.left_hand.detected
    assert len(fl.landmarks.pose.landmarks) == 33
    assert len(fl.landmarks.left_hand.landmarks) == 21
    assert fl.landmarks.metadata is not None
    assert fl.landmarks.metadata.backend == "synthetic"


def test_batch_and_stream() -> None:
    registry = PerceptionRegistry(
        PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC)
    )
    extractor = registry.create_extractor()
    items = [
        (PerceptionFrame(frame_index=i, video_id="b", width=32, height=32), None)
        for i in range(5)
    ]
    batch = BatchExtractor(extractor, batch_size=2).extract(items, video_id="b")
    assert batch.statistics.frame_count == 5
    assert batch.statistics.frames_with_pose == 5


def test_pipeline_with_video_reader(tmp_path: Path) -> None:
    path = tmp_path / "clip.mp4"
    path.write_bytes(b"\x00\x00video")
    backend = SyntheticBackend(video_id="clip", frame_count=4, fps=10, path=path)
    registry = PerceptionRegistry(PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC))
    extractor = registry.create_extractor("synthetic")
    bridge = FrameExtractor()
    with VideoReader(path, backend=backend) as reader, extractor:
        items = list(bridge.from_reader(reader))
        result = extractor.extract_video_result(items, video_id="clip")
    assert len(result.frames) == 4


def test_validator_missing_hands_and_invalid_coords() -> None:
    engine = SyntheticHolisticEngine(
        include_left_hand=False,
        include_right_hand=False,
        include_pose=True,
        include_face=False,
    )
    frame = PerceptionFrame(frame_index=0, video_id="v", width=64, height=64)
    landmarks = engine.process_rgb(None, frame=frame)
    report = LandmarkValidator().validate_holistic(landmarks)
    assert report.status is ValidationStatus.WARNINGS
    assert any(i.code == "missing_hands" for i in report.issues)

    bad = Landmark(index=0, x=5.0, y=0.1)
    landmarks.pose.landmarks = LandmarkList(landmarks=[bad], expected_count=33)
    landmarks.pose.detected = True
    report2 = LandmarkValidator().validate_holistic(landmarks)
    assert any(i.code == "invalid_coordinates" for i in report2.issues)


def test_converter_pose() -> None:
    raw = [_FakeLM(0.1 * i, 0.2) for i in range(33)]
    pose = convert_pose_landmarks(raw)
    assert pose.detected
    assert len(pose.landmarks) == 33


def test_cache(tmp_path: Path) -> None:
    cache = PerceptionCache(capacity=2)
    registry = PerceptionRegistry(PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC))
    extractor = registry.create_extractor("synthetic")
    frame = PerceptionFrame(frame_index=0, video_id="c", width=16, height=16)
    with extractor:
        fl = extractor.extract_frame(frame)
    key = cache.key("c", 0, "synthetic")
    cache.put_frame(key, fl)
    assert cache.get_frame(key) is fl
    with pytest.raises(PerceptionCacheError):
        cache.frames.put("x", object())


def test_exporter(tmp_path: Path) -> None:
    registry = PerceptionRegistry(PerceptionConfig(backend=PerceptionBackendKind.SYNTHETIC))
    extractor = registry.create_extractor("synthetic")
    items = [
        (PerceptionFrame(frame_index=0, video_id="e", width=16, height=16), None)
    ]
    with extractor:
        result = extractor.extract_video_result(items, video_id="e")
    out_json = LandmarkExporter().export_json(result, tmp_path / "out.json")
    out_csv = LandmarkExporter().export_csv(result, tmp_path / "out.csv")
    assert out_json.is_file()
    assert "pose" in out_csv.read_text(encoding="utf-8")
    with pytest.raises(PerceptionExportError):
        LandmarkExporter().export_parquet(result, tmp_path / "out.parquet")


def test_registry_info() -> None:
    info = PerceptionRegistry().info()
    assert "available_backends" in info
    assert "synthetic" in info["available_backends"]


def test_cli_perception(tmp_path: Path) -> None:
    info = runner.invoke(app, ["perception", "info"])
    assert info.exit_code == 0, info.stdout
    payload = json.loads(info.stdout)
    assert "config" in payload

    out = tmp_path / "extract.json"
    extract = runner.invoke(
        app,
        [
            "perception",
            "extract",
            "-o",
            str(out),
            "-n",
            "2",
            "-b",
            "synthetic",
        ],
    )
    assert extract.exit_code == 0, extract.stdout
    assert out.is_file()

    validate = runner.invoke(app, ["perception", "validate", str(out)])
    assert validate.exit_code == 0, validate.stdout

    csv_out = tmp_path / "landmarks.csv"
    export = runner.invoke(
        app,
        ["perception", "export", str(out), "-o", str(csv_out), "-f", "csv"],
    )
    assert export.exit_code == 0, export.stdout
    assert csv_out.is_file()

    inspect = runner.invoke(app, ["perception", "inspect", "-n", "1", "-b", "synthetic"])
    assert inspect.exit_code == 0, inspect.stdout
