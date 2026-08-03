"""Phase 1 dataset management tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from typer.testing import CliRunner

from signverse.data.config_loader import load_dataset_config, parse_dataset_config
from signverse.data.discovery import DatasetDiscovery
from signverse.data.download import DatasetDownloadManager
from signverse.data.errors import DatasetConfigError, DatasetNotFoundError
from signverse.data.license_manager import LicenseManager
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.schemas import (
    DatasetConfig,
    ValidationStatus,
    VideoMetadata,
)
from signverse.data.validator import DatasetValidator, sha256_file
from signverse.presentation.cli.main import app

runner = CliRunner()


def _write_min_config(path: Path, dataset_id: str = "demo") -> Path:
    payload = {
        "dataset": {
            "id": dataset_id,
            "name": "Demo Dataset",
            "version": "1.0.0",
            "tier": "primary",
            "languages": ["asl"],
            "source": {
                "download_url": "https://example.com/demo.zip",
                "citation": "Demo et al.",
            },
            "license": {
                "name": "Demo License",
                "commercial_use": "forbidden",
                "attribution_required": True,
                "redistribution": "forbidden",
            },
        },
        "layout": {
            "raw_subdir": f"raw/{dataset_id}",
            "expected_directories": ["videos"],
            "expected_files": ["labels.json"],
            "annotation_files": ["labels.json"],
        },
        "validation": {
            "require_raw_root": True,
            "require_all_expected_directories": True,
            "require_all_expected_files": True,
            "require_annotation_files": True,
            "detect_duplicate_filenames": True,
        },
        "integrity": {"archive_sha256": None, "annotation_sha256": None},
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    return path


@pytest.fixture
def sandbox(tmp_path: Path) -> DataPaths:
    # Minimal repo root with configs/datasets + data tree
    (tmp_path / "configs" / "datasets").mkdir(parents=True)
    (tmp_path / "configs" / "default.yaml").write_text(
        "app:\n  name: Test\npaths:\n  data_dir: data\n",
        encoding="utf-8",
    )
    for sub in (
        "raw",
        "interim/cleaned",
        "processed/landmarks",
        "manifests",
        "metadata",
        "cache",
        "downloads",
        "external",
    ):
        (tmp_path / "data" / sub).mkdir(parents=True)
    return DataPaths(repo_root=tmp_path, data_dir="data")


def test_video_metadata_schema_validation() -> None:
    meta = VideoMetadata(
        video_id="v1",
        dataset="wlasl",
        split="train",
        fps=25.0,
        frame_count=100,
    )
    assert meta.video_id == "v1"
    with pytest.raises(ValidationError):
        VideoMetadata(video_id="v2", dataset="wlasl", fps=-1)


def test_parse_dataset_config_requires_license() -> None:
    with pytest.raises(DatasetConfigError):
        parse_dataset_config(
            {
                "dataset": {"id": "x", "name": "X"},
                "layout": {"raw_subdir": "raw/x"},
            }
        )


def test_registry_register_and_list(sandbox: DataPaths) -> None:
    cfg_path = _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    registry = DatasetRegistry(paths=sandbox)
    assert "demo" in registry.list_ids()
    cfg = registry.get_config("demo")
    assert cfg.dataset.name == "Demo Dataset"
    assert registry.locate("demo") == sandbox.data_root / "raw" / "demo"
    reloaded = load_dataset_config(cfg_path)
    registry.register(reloaded)
    with pytest.raises(DatasetNotFoundError):
        registry.get_config("missing")


def test_validator_not_present_on_empty_scaffold(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    raw = sandbox.data_root / "raw" / "demo"
    raw.mkdir(parents=True)
    (raw / "README.md").write_text("placeholder", encoding="utf-8")
    registry = DatasetRegistry(paths=sandbox)
    report = DatasetValidator(registry=registry).validate("demo")
    assert report.status == ValidationStatus.NOT_PRESENT
    assert report.error_count() >= 1


def test_validator_valid_when_structure_complete(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    raw = sandbox.data_root / "raw" / "demo"
    (raw / "videos").mkdir(parents=True)
    labels = raw / "labels.json"
    labels.write_text("{}", encoding="utf-8")
    registry = DatasetRegistry(paths=sandbox)
    report = DatasetValidator(registry=registry).validate("demo")
    assert report.status == ValidationStatus.VALID
    assert report.ok


def test_validator_checksum_mismatch(sandbox: DataPaths) -> None:
    path = _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw = sandbox.data_root / "raw" / "demo"
    (raw / "videos").mkdir(parents=True)
    labels = raw / "labels.json"
    labels.write_text("{}", encoding="utf-8")
    data["integrity"]["annotation_sha256"] = "0" * 64
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    registry = DatasetRegistry(paths=sandbox)
    report = DatasetValidator(registry=registry).validate("demo")
    assert report.status == ValidationStatus.INVALID
    assert report.checksum_ok is False


def test_validator_detects_duplicate_filenames(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    raw = sandbox.data_root / "raw" / "demo"
    (raw / "videos" / "a").mkdir(parents=True)
    (raw / "videos" / "b").mkdir(parents=True)
    (raw / "labels.json").write_text("{}", encoding="utf-8")
    (raw / "videos" / "a" / "clip.mp4").write_bytes(b"1")
    (raw / "videos" / "b" / "clip.mp4").write_bytes(b"2")
    registry = DatasetRegistry(paths=sandbox)
    report = DatasetValidator(registry=registry).validate("demo")
    assert report.duplicate_filenames
    assert report.status == ValidationStatus.VALID  # duplicates are warnings


def test_manifest_build_and_save(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    registry = DatasetRegistry(paths=sandbox)
    report = DatasetValidator(registry=registry).validate("demo")
    manifest = registry.write_manifest("demo", report=report)
    assert manifest.dataset_id == "demo"
    assert manifest.number_of_videos is None
    assert manifest.number_of_classes is None
    loaded = registry.load_manifest("demo")
    assert loaded is not None
    assert loaded.validation_status == report.status
    disk = json.loads(sandbox.manifest_path("demo").read_text(encoding="utf-8"))
    assert disk["dataset_id"] == "demo"


def test_license_manager(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    registry = DatasetRegistry(paths=sandbox)
    mgr = LicenseManager(registry=registry)
    summary = mgr.summary("demo")
    assert summary["attribution_required"] is True
    assert summary["commercial_usage"] == "forbidden"
    assert mgr.get_citation("demo") == "Demo et al."


def test_discovery_registered_and_unknown(sandbox: DataPaths) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    (sandbox.data_root / "raw" / "demo").mkdir(parents=True)
    unknown = sandbox.data_root / "raw" / "mystery"
    unknown.mkdir()
    (unknown / "clip.mp4").write_bytes(b"x")
    registry = DatasetRegistry(paths=sandbox)
    rows = DatasetDiscovery(registry=registry).discover()
    ids = {r.dataset_id for r in rows}
    assert "demo" in ids
    assert "mystery" in ids
    mystery = next(r for r in rows if r.dataset_id == "mystery")
    assert mystery.config_found is False
    assert mystery.has_raw_content is True


def test_download_manager_skips_when_checksum_matches(
    sandbox: DataPaths, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    registry = DatasetRegistry(paths=sandbox)
    dest = sandbox.downloads_dir / "demo.download"
    dest.write_bytes(b"hello-data")
    digest = sha256_file(dest)
    cfg = registry.get_config("demo")
    # force expected checksum via register override
    data = cfg.model_dump()
    data["integrity"]["archive_sha256"] = digest
    registry.register(DatasetConfig.model_validate(data))

    def _fail(*_a: object, **_k: object) -> object:
        raise AssertionError("network should not be used")

    monkeypatch.setattr("urllib.request.urlopen", _fail)
    manager = DatasetDownloadManager(registry=registry, paths=sandbox)
    result = manager.download("demo", destination=dest)
    assert result.checksum_ok is True
    assert result.attempts == 0


def test_cli_datasets_list_and_info(sandbox: DataPaths, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    monkeypatch.chdir(sandbox.repo_root)
    # Point DataPaths resolve via cwd configs/default.yaml
    result = runner.invoke(app, ["datasets", "list"])
    assert result.exit_code == 0
    assert "demo" in result.stdout
    info = runner.invoke(app, ["datasets", "info", "demo"])
    assert info.exit_code == 0
    assert "Demo Dataset" in info.stdout


def test_cli_validate_and_manifest(sandbox: DataPaths, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_min_config(sandbox.configs_dir / "demo.yaml", "demo")
    raw = sandbox.data_root / "raw" / "demo"
    (raw / "videos").mkdir(parents=True)
    (raw / "labels.json").write_text("{}", encoding="utf-8")
    monkeypatch.chdir(sandbox.repo_root)
    val = runner.invoke(app, ["datasets", "validate", "--dataset", "demo", "--write-manifest"])
    assert val.exit_code == 0
    assert "status=valid" in val.stdout
    man = runner.invoke(app, ["datasets", "manifest", "demo"])
    assert man.exit_code == 0
    assert "demo" in man.stdout
    status = runner.invoke(app, ["datasets", "status"])
    assert status.exit_code == 0
    assert "demo" in status.stdout


def test_repo_configs_load_without_error() -> None:
    """Project configs for supported datasets must parse cleanly."""
    from signverse.application.config import resolve_repo_root

    root = resolve_repo_root()
    paths = DataPaths(repo_root=root)
    registry = DatasetRegistry(paths=paths)
    for expected in ("wlasl", "phoenix", "include", "lsat", "autsl"):
        assert registry.is_registered(expected)
        lic = LicenseManager(registry=registry).summary(expected)
        assert lic["license"]
        assert lic["attribution_required"] is True
