"""Discover datasets placed under data/raw without preprocessing."""

from __future__ import annotations

from pathlib import Path

from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.schemas import DiscoveredDataset, ValidationStatus


class DatasetDiscovery:
    """Scan the raw data root and correlate folders with configs/manifests."""

    def __init__(
        self,
        registry: DatasetRegistry | None = None,
        paths: DataPaths | None = None,
    ) -> None:
        self._registry = registry or DatasetRegistry(paths=paths)
        self._paths = self._registry.paths

    def discover(self) -> list[DiscoveredDataset]:
        results: list[DiscoveredDataset] = []
        known_dirs: dict[str, str] = {}
        for config in self._registry.list_configs():
            raw = self._paths.raw_dataset_dir(config.layout.raw_subdir)
            known_dirs[str(raw.resolve())] = config.dataset.id

        # Discover registered datasets
        for dataset_id in self._registry.list_ids():
            results.append(self._describe(dataset_id))

        # Discover unexpected raw folders
        raw_root = self._paths.raw_dir
        if raw_root.is_dir():
            for child in sorted(raw_root.iterdir()):
                if not child.is_dir():
                    continue
                if child.name.startswith("."):
                    continue
                resolved = str(child.resolve())
                if resolved in known_dirs:
                    continue
                results.append(
                    DiscoveredDataset(
                        dataset_id=child.name,
                        version=None,
                        directory=resolved,
                        manifest_path=None,
                        validation_status=ValidationStatus.UNKNOWN,
                        config_found=False,
                        has_raw_content=self._has_payload(child),
                    )
                )
        return results

    def _describe(self, dataset_id: str) -> DiscoveredDataset:
        config = self._registry.get_config(dataset_id)
        raw = self._registry.locate(dataset_id)
        manifest = self._registry.load_manifest(dataset_id)
        status = (
            manifest.validation_status
            if manifest is not None
            else (
                ValidationStatus.PRESENT_UNVALIDATED
                if raw.is_dir() and self._has_payload(raw)
                else ValidationStatus.NOT_PRESENT
            )
        )
        return DiscoveredDataset(
            dataset_id=dataset_id,
            version=config.dataset.version,
            directory=str(raw),
            manifest_path=(
                str(self._paths.manifest_path(dataset_id))
                if self._paths.manifest_path(dataset_id).is_file()
                else None
            ),
            validation_status=status,
            config_found=True,
            has_raw_content=self._has_payload(raw) if raw.is_dir() else False,
        )

    def _has_payload(self, directory: Path) -> bool:
        if not directory.is_dir():
            return False
        for path in directory.rglob("*"):
            if path.is_file() and path.name not in {"README.md", ".gitkeep"}:
                return True
        return False
