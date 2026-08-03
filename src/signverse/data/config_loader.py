"""Load and normalize dataset YAML configurations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from signverse.data.errors import DatasetConfigError, DatasetNotFoundError
from signverse.data.paths import DataPaths
from signverse.data.schemas import DatasetConfig


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise DatasetConfigError(f"Dataset config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if data is None:
        raise DatasetConfigError(f"Dataset config is empty: {path}")
    if not isinstance(data, dict):
        raise DatasetConfigError(f"Dataset config root must be a mapping: {path}")
    return data


def parse_dataset_config(data: dict[str, Any], *, source: str | None = None) -> DatasetConfig:
    try:
        return DatasetConfig.model_validate(data)
    except Exception as exc:  # pydantic ValidationError
        where = f" ({source})" if source else ""
        raise DatasetConfigError(f"Invalid dataset configuration{where}: {exc}") from exc


def load_dataset_config(path: Path) -> DatasetConfig:
    return parse_dataset_config(load_yaml_mapping(path), source=str(path))


def list_config_ids(paths: DataPaths) -> list[str]:
    if not paths.configs_dir.is_dir():
        return []
    return sorted(p.stem for p in paths.configs_dir.glob("*.yaml") if p.is_file())


def load_config_for_id(paths: DataPaths, dataset_id: str) -> DatasetConfig:
    path = paths.config_path(dataset_id)
    if not path.is_file():
        raise DatasetNotFoundError(dataset_id)
    config = load_dataset_config(path)
    if config.dataset.id != dataset_id:
        raise DatasetConfigError(
            f"Config id mismatch: filename={dataset_id!r} dataset.id={config.dataset.id!r}"
        )
    return config
