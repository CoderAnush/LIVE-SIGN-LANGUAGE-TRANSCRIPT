"""Dataset registry — config load, locate, validate hooks, metadata access."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from signverse.data.config_loader import list_config_ids, load_config_for_id, load_dataset_config
from signverse.data.errors import DatasetNotFoundError
from signverse.data.paths import DataPaths
from signverse.data.schemas import (
    DatasetConfig,
    DatasetManifest,
    ValidationReport,
    ValidationStatus,
)


class DatasetRegistry:
    """Register and resolve datasets without preprocessing."""

    def __init__(self, paths: DataPaths | None = None) -> None:
        self.paths = paths or DataPaths()
        self._configs: dict[str, DatasetConfig] = {}
        self.reload()

    def reload(self) -> None:
        """Discover configs under configs/datasets and register them."""
        self._configs.clear()
        for dataset_id in list_config_ids(self.paths):
            config = load_config_for_id(self.paths, dataset_id)
            self._configs[dataset_id] = config

    def register(self, config: DatasetConfig | Path | str) -> DatasetConfig:
        """Register a config object or load from a YAML path."""
        if isinstance(config, DatasetConfig):
            parsed = config
        else:
            parsed = load_dataset_config(Path(config))
        self._configs[parsed.dataset.id] = parsed
        return parsed

    def is_registered(self, dataset_id: str) -> bool:
        return dataset_id in self._configs

    def list_ids(self) -> list[str]:
        return sorted(self._configs)

    def list_configs(self) -> list[DatasetConfig]:
        return [self._configs[k] for k in self.list_ids()]

    def get_config(self, dataset_id: str) -> DatasetConfig:
        if dataset_id not in self._configs:
            raise DatasetNotFoundError(dataset_id)
        return self._configs[dataset_id]

    def locate(self, dataset_id: str) -> Path:
        """Absolute path to the dataset raw root (may not exist yet)."""
        config = self.get_config(dataset_id)
        return self.paths.raw_dataset_dir(config.layout.raw_subdir)

    def load_manifest(self, dataset_id: str) -> DatasetManifest | None:
        path = self.paths.manifest_path(dataset_id)
        if not path.is_file():
            return None
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        return DatasetManifest.model_validate(data)

    def save_manifest(self, manifest: DatasetManifest) -> Path:
        self.paths.manifests_dir.mkdir(parents=True, exist_ok=True)
        path = self.paths.manifest_path(manifest.dataset_id)
        with path.open("w", encoding="utf-8") as handle:
            json.dump(manifest.model_dump(mode="json"), handle, indent=2, sort_keys=True)
            handle.write("\n")
        return path

    def build_manifest(
        self,
        dataset_id: str,
        *,
        report: ValidationReport | None = None,
    ) -> DatasetManifest:
        """Build a manifest from config + optional validation report.

        Does not invent video/class counts. Those fields stay null until
        populated by real inventory steps in later phases.
        """
        config = self.get_config(dataset_id)
        raw = self.locate(dataset_id)
        missing: list[str] = []
        status = ValidationStatus.UNKNOWN
        if report is not None:
            missing = list(report.missing_files) + [
                f"dir:{d}" for d in report.missing_directories
            ]
            status = report.status
        elif raw.is_dir():
            status = ValidationStatus.PRESENT_UNVALIDATED
        else:
            status = ValidationStatus.NOT_PRESENT

        identity = config.dataset
        return DatasetManifest(
            dataset_name=identity.name,
            dataset_id=identity.id,
            version=identity.version,
            source=identity.source,
            license=identity.license,
            download_url=identity.source.download_url,
            citation=identity.source.citation,
            number_of_videos=None,
            number_of_classes=None,
            languages=list(identity.languages),
            checksum=config.integrity.archive_sha256 or config.integrity.annotation_sha256,
            last_update=datetime.now(UTC),
            expected_directory_layout=config.layout,
            missing_files=missing,
            validation_status=status,
            raw_path=str(raw),
            config_path=str(self.paths.config_path(dataset_id)),
            notes=(
                "Counts remain null until a real inventory is produced from on-disk content."
            ),
        )

    def write_manifest(
        self,
        dataset_id: str,
        *,
        report: ValidationReport | None = None,
    ) -> DatasetManifest:
        manifest = self.build_manifest(dataset_id, report=report)
        self.save_manifest(manifest)
        return manifest

    def metadata_summary(self, dataset_id: str) -> dict[str, object]:
        """Provide metadata sufficient for consumers without dataset-specific branches."""
        config = self.get_config(dataset_id)
        manifest = self.load_manifest(dataset_id)
        raw = self.locate(dataset_id)
        return {
            "dataset_id": config.dataset.id,
            "name": config.dataset.name,
            "display_name": config.dataset.display_name or config.dataset.name,
            "version": config.dataset.version,
            "tier": config.dataset.tier.value,
            "languages": list(config.dataset.languages),
            "raw_path": str(raw),
            "raw_exists": raw.is_dir(),
            "layout": config.layout.model_dump(),
            "license": config.dataset.license.model_dump(),
            "source": config.dataset.source.model_dump(),
            "validation_status": (
                manifest.validation_status.value if manifest else ValidationStatus.UNKNOWN.value
            ),
            "manifest_path": str(self.paths.manifest_path(dataset_id)),
            "config_path": str(self.paths.config_path(dataset_id)),
        }
