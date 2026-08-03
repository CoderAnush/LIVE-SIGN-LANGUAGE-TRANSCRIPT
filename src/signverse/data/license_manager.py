"""License and citation presentation for datasets."""

from __future__ import annotations

from signverse.data.errors import DatasetNotFoundError
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.schemas import LicenseInfo


class LicenseManager:
    """Expose license, citation, and usage restrictions for registered datasets."""

    def __init__(
        self,
        registry: DatasetRegistry | None = None,
        paths: DataPaths | None = None,
    ) -> None:
        self._registry = registry or DatasetRegistry(paths=paths)
        self._paths = self._registry.paths

    def get_license(self, dataset_id: str) -> LicenseInfo:
        config = self._registry.get_config(dataset_id)
        return config.dataset.license

    def get_citation(self, dataset_id: str) -> str | None:
        config = self._registry.get_config(dataset_id)
        return config.dataset.source.citation

    def commercial_allowed(self, dataset_id: str) -> bool:
        license_info = self.get_license(dataset_id)
        return license_info.commercial_use.value == "allowed"

    def attribution_required(self, dataset_id: str) -> bool:
        return self.get_license(dataset_id).attribution_required

    def summary(self, dataset_id: str) -> dict[str, object]:
        if not self._registry.is_registered(dataset_id):
            raise DatasetNotFoundError(dataset_id)
        config = self._registry.get_config(dataset_id)
        lic = config.dataset.license
        return {
            "dataset_id": dataset_id,
            "license": lic.name,
            "spdx": lic.spdx,
            "url": lic.url,
            "citation": config.dataset.source.citation,
            "restrictions": lic.notes,
            "commercial_usage": lic.commercial_use.value,
            "attribution_required": lic.attribution_required,
            "redistribution": lic.redistribution.value,
        }
