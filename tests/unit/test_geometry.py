"""Phase 5 geometry engine unit tests."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.geometry.calculators.angles import make_joint_angle
from signverse.geometry.calculators.distances import joint_distance
from signverse.geometry.calculators.vectors import bone_vector
from signverse.geometry.config import GeometryConfig
from signverse.geometry.exceptions import GeometryExportError
from signverse.geometry.exporter import GeometryExporter
from signverse.geometry.geometry_engine import GeometryEngine
from signverse.geometry.registry import GeometryRegistry
from signverse.geometry.types import JointName, ValidationStatus
from signverse.geometry.utils import Vec3
from signverse.geometry.validator import GeometryValidator
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import PerceptionBackendKind
from signverse.presentation.cli.main import app

runner = CliRunner()


@pytest.fixture
def holistic():
    perc = PerceptionRegistry()
    extractor = perc.create_extractor(PerceptionBackendKind.SYNTHETIC)
    with extractor:
        fl = extractor.extract_frame(
            PerceptionFrame(frame_index=0, video_id="g", width=64, height=64)
        )
    return fl.landmarks


def test_angle_math() -> None:
    b = Vec3(0, 0, 0)
    # A-B-C: (1,0)-(0,0)-(0,1) → 90°
    ang = make_joint_angle(JointName.WRIST, Vec3(1, 0, 0), b, Vec3(0, 1, 0))
    assert ang is not None
    assert ang.radians is not None
    assert abs(ang.radians - math.pi / 2) < 1e-6


def test_vector_and_distance() -> None:
    v = bone_vector("test", Vec3(0, 0, 0), Vec3(3, 4, 0))
    assert v is not None
    assert abs((v.length or 0) - 5.0) < 1e-6
    assert joint_distance(Vec3(0, 0, 0), Vec3(3, 4, 0)) == pytest.approx(5.0)


def test_engine_compute(holistic) -> None:
    engine = GeometryEngine(GeometryConfig(normalize_scale=True))
    geom = engine.compute(holistic)
    assert geom.left_hand.detected
    assert geom.right_hand.detected
    assert geom.pose.detected
    assert len(geom.left_hand.angles) >= 10
    assert geom.left_hand.thumb_index_distance is not None
    assert geom.statistics.joint_angle_count > 0
    assert geom.statistics.completeness_ratio == pytest.approx(1.0)
    assert geom.normalized is True


def test_handedness_mirror(holistic) -> None:
    cfg = GeometryConfig(mirror_left_to_right_canonical=True, normalize_scale=False)
    geom = GeometryEngine(cfg).compute(holistic)
    assert geom.left_hand.mirrored_to_canonical is True


def test_validator_ok(holistic) -> None:
    geom = GeometryEngine().compute(holistic)
    report = GeometryValidator().validate(geom)
    assert report.status in {ValidationStatus.VALID, ValidationStatus.WARNINGS}
    assert report.error_count() == 0


def test_registry_cache(holistic) -> None:
    registry = GeometryRegistry(GeometryConfig(cache_enabled=True, cache_capacity=8))
    a = registry.compute(holistic)
    b = registry.compute(holistic)
    assert a.statistics.joint_angle_count == b.statistics.joint_angle_count
    assert len(registry.cache.results) >= 1


def test_exporter(tmp_path: Path, holistic) -> None:
    geom = GeometryEngine().compute(holistic)
    exporter = GeometryExporter()
    j = exporter.export_json(geom, tmp_path / "g.json")
    c = exporter.export_csv(geom, tmp_path / "g.csv")
    assert j.is_file()
    assert "angle" in c.read_text(encoding="utf-8")
    with pytest.raises(GeometryExportError):
        exporter.export(geom, tmp_path / "g.parquet", fmt="parquet")


def test_orientation_present(holistic) -> None:
    geom = GeometryEngine().compute(holistic)
    assert geom.left_hand.palm_orientation is not None
    assert geom.pose.body_orientation is not None


def test_cli_geometry(tmp_path: Path) -> None:
    info = runner.invoke(app, ["geometry", "info"])
    assert info.exit_code == 0, info.stdout

    out = tmp_path / "geom.json"
    compute = runner.invoke(app, ["geometry", "compute", "-o", str(out), "--synthetic"])
    assert compute.exit_code == 0, compute.stdout
    assert out.is_file()

    validate = runner.invoke(app, ["geometry", "validate", str(out)])
    assert validate.exit_code == 0, validate.stdout

    csv_out = tmp_path / "geom.csv"
    export = runner.invoke(
        app, ["geometry", "export", str(out), "-o", str(csv_out), "-f", "csv"]
    )
    assert export.exit_code == 0, export.stdout

    inspect = runner.invoke(app, ["geometry", "inspect"])
    assert inspect.exit_code == 0, inspect.stdout
    payload = json.loads(inspect.stdout)
    assert payload["left_hand_angles"] > 0
