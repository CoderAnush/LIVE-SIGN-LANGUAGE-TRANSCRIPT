"""Phase 6 feature engineering unit tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from signverse.features.config import FeatureConfig
from signverse.features.encoding import encode_bool, one_hot
from signverse.features.exceptions import FeatureExportError
from signverse.features.exporter import FeatureExporter
from signverse.features.feature_engine import FeatureEngine
from signverse.features.feature_pipeline import FeaturePipeline
from signverse.features.normalization import apply_normalization
from signverse.features.registry import FeatureRegistry
from signverse.features.selectors import select_by_prefix
from signverse.features.types import NormalizationMethod, ValidationStatus
from signverse.features.validator import FeatureValidator
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.registry import GeometryRegistry
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.registry import PerceptionRegistry
from signverse.perception.types import PerceptionBackendKind
from signverse.presentation.cli.main import app

runner = CliRunner()


@pytest.fixture
def skeleton() -> SkeletonGeometry:
    perc = PerceptionRegistry()
    extractor = perc.create_extractor(PerceptionBackendKind.SYNTHETIC)
    with extractor:
        fl = extractor.extract_frame(
            PerceptionFrame(frame_index=0, video_id="f", width=64, height=64)
        )
    return GeometryRegistry().compute(fl.landmarks)


def test_normalization_methods() -> None:
    values = [0.0, 5.0, 10.0]
    mm = apply_normalization(values, NormalizationMethod.MINMAX)
    assert mm[0] == pytest.approx(0.0)
    assert mm[-1] == pytest.approx(1.0)
    z = apply_normalization(values, NormalizationMethod.ZSCORE)
    assert abs(sum(z) / len(z)) < 1e-9
    s = apply_normalization(values, NormalizationMethod.SCALE, scale_factor=2.0)
    assert s[1] == pytest.approx(10.0)
    length = apply_normalization([3.0, 4.0], NormalizationMethod.LENGTH)
    assert abs((length[0] ** 2 + length[1] ** 2) - 1.0) < 1e-6


def test_encoding() -> None:
    assert encode_bool(True) == 1.0
    assert encode_bool(False) == 0.0
    hot = one_hot("b", ["a", "b", "c"])
    assert hot == [0.0, 1.0, 0.0]


def test_engine_compute(skeleton: SkeletonGeometry) -> None:
    features = FeatureEngine().compute(skeleton)
    assert features.vector.dimension() > 20
    assert len(features.vector.names) == len(features.vector.values)
    assert features.feature_schema.dimension() == features.vector.dimension()
    assert "hand_left_detected" in features.vector.names
    assert "symmetry_score" in features.vector.names
    assert features.statistics.dimension == features.vector.dimension()
    assert features.metadata.normalization == NormalizationMethod.NONE


def test_pipeline_and_validator(skeleton: SkeletonGeometry) -> None:
    pipe = FeaturePipeline()
    features, report = pipe.run(skeleton)
    assert report is not None
    assert report.status in {ValidationStatus.VALID, ValidationStatus.WARNINGS}
    assert FeatureValidator().validate(features).error_count() == 0


def test_selectors(skeleton: SkeletonGeometry) -> None:
    vector = FeatureEngine().compute(skeleton).vector
    hands = select_by_prefix(vector, "hand_")
    assert hands.dimension() > 0
    assert all(n.startswith("hand_") for n in hands.names)


def test_registry_cache(skeleton: SkeletonGeometry) -> None:
    reg = FeatureRegistry(FeatureConfig(cache_enabled=True))
    a = reg.compute(skeleton)
    b = reg.compute(skeleton)
    assert a.vector.dimension() == b.vector.dimension()
    assert len(reg.cache.results) >= 1


def test_exporter(tmp_path: Path, skeleton: SkeletonGeometry) -> None:
    features = FeatureEngine().compute(skeleton)
    exp = FeatureExporter()
    j = exp.export_json(features, tmp_path / "f.json")
    c = exp.export_csv(features, tmp_path / "f.csv")
    assert j.is_file()
    assert "hand_left_detected" in c.read_text(encoding="utf-8")
    with pytest.raises(FeatureExportError):
        exp.export(features, tmp_path / "f.parquet", fmt="parquet")


def test_cli_features(tmp_path: Path) -> None:
    info = runner.invoke(app, ["features", "info"])
    assert info.exit_code == 0, info.stdout
    out = tmp_path / "feat.json"
    compute = runner.invoke(app, ["features", "compute", "-o", str(out), "--synthetic"])
    assert compute.exit_code == 0, compute.stdout
    validate = runner.invoke(app, ["features", "validate", str(out)])
    assert validate.exit_code == 0, validate.stdout
    csv_out = tmp_path / "feat.csv"
    export = runner.invoke(app, ["features", "export", str(out), "-o", str(csv_out), "-f", "csv"])
    assert export.exit_code == 0, export.stdout
    inspect = runner.invoke(app, ["features", "inspect"])
    assert inspect.exit_code == 0, inspect.stdout
    payload = json.loads(inspect.stdout)
    assert payload["dimension"] > 0
    assert payload["temporal"] is False
