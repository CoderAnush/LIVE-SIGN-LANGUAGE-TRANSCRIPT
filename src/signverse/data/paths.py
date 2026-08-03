"""Filesystem path helpers for the data root layout."""

from __future__ import annotations

from pathlib import Path

from signverse.application.config import ConfigurationManager, resolve_repo_root


class DataPaths:
    """Resolve dataset-related paths from configuration (no hardcoded machine paths)."""

    def __init__(
        self,
        *,
        repo_root: Path | None = None,
        data_dir: Path | str | None = None,
    ) -> None:
        self.repo_root = (repo_root or resolve_repo_root()).resolve()
        if data_dir is None:
            cfg = ConfigurationManager(repo_root=self.repo_root)
            settings = cfg.settings()
            data_dir = settings.paths.data_dir
        candidate = Path(data_dir)
        self.data_root = (
            candidate if candidate.is_absolute() else (self.repo_root / candidate)
        ).resolve()

    @property
    def configs_dir(self) -> Path:
        return self.repo_root / "configs" / "datasets"

    @property
    def raw_dir(self) -> Path:
        return self.data_root / "raw"

    @property
    def manifests_dir(self) -> Path:
        return self.data_root / "manifests"

    @property
    def metadata_dir(self) -> Path:
        return self.data_root / "metadata"

    @property
    def cache_dir(self) -> Path:
        return self.data_root / "cache"

    @property
    def downloads_dir(self) -> Path:
        return self.data_root / "downloads"

    @property
    def external_dir(self) -> Path:
        return self.data_root / "external"

    def raw_dataset_dir(self, raw_subdir: str) -> Path:
        """Return absolute path for a layout.raw_subdir value."""
        sub = Path(raw_subdir)
        if sub.is_absolute():
            return sub.resolve()
        return (self.data_root / sub).resolve()

    def manifest_path(self, dataset_id: str) -> Path:
        return self.manifests_dir / f"{dataset_id}.json"

    def config_path(self, dataset_id: str) -> Path:
        return self.configs_dir / f"{dataset_id}.yaml"
