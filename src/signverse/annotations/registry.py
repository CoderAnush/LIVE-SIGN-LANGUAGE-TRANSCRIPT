"""Annotation registry — locate adapters, load canonical bundles."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from signverse.annotations.adapters import AnnotationAdapter, builtin_adapters
from signverse.annotations.exceptions import AnnotationNotFoundError
from signverse.annotations.models import AnnotationBundle
from signverse.annotations.parser import AnnotationParser

if TYPE_CHECKING:
    from signverse.data.paths import DataPaths
    from signverse.data.registry import DatasetRegistry


class AnnotationRegistry:
    """Plugin-style registry of per-dataset annotation adapters.

    Downstream code obtains :class:`AnnotationBundle` only — never native rows.
    """

    def __init__(
        self,
        *,
        dataset_registry: DatasetRegistry | None = None,
        paths: DataPaths | None = None,
        parser: AnnotationParser | None = None,
        auto_register_builtins: bool = True,
    ) -> None:
        self._parser = parser or AnnotationParser()
        self._adapters: dict[str, AnnotationAdapter] = {}
        self._dataset_registry = dataset_registry
        self._paths = paths

        if auto_register_builtins:
            for adapter in builtin_adapters():
                self.register(adapter)

    def register(self, adapter: AnnotationAdapter) -> None:
        """Register or replace an adapter by ``dataset_id``."""
        if not adapter.dataset_id:
            raise ValueError("adapter.dataset_id must be set")
        self._adapters[adapter.dataset_id] = adapter

    def unregister(self, dataset_id: str) -> None:
        self._adapters.pop(dataset_id, None)

    def is_registered(self, dataset_id: str) -> bool:
        return dataset_id in self._adapters

    def list_ids(self) -> list[str]:
        return sorted(self._adapters)

    def get_adapter(self, dataset_id: str) -> AnnotationAdapter:
        try:
            return self._adapters[dataset_id]
        except KeyError as exc:
            raise AnnotationNotFoundError(dataset_id) from exc

    def describe(self, dataset_id: str) -> dict[str, object]:
        adapter = self.get_adapter(dataset_id)
        return {
            "dataset_id": adapter.dataset_id,
            "display_name": adapter.display_name or adapter.dataset_id,
            "dataset_version": adapter.dataset_version,
            "languages": list(adapter.languages),
            "adapter_class": type(adapter).__name__,
        }

    def list_info(self) -> list[dict[str, object]]:
        return [self.describe(dataset_id) for dataset_id in self.list_ids()]

    def resolve_raw_root(self, dataset_id: str) -> Path:
        """Resolve raw dataset root via Phase 1 registry when available."""
        if self._dataset_registry is not None:
            return self._dataset_registry.locate(dataset_id)
        if self._paths is not None:
            return self._paths.raw_dataset_dir(dataset_id)
        from signverse.data.paths import DataPaths
        from signverse.data.registry import DatasetRegistry

        return DatasetRegistry(paths=DataPaths()).locate(dataset_id)

    def load(
        self,
        dataset_id: str,
        *,
        raw_root: Path | None = None,
        annotation_path: Path | None = None,
    ) -> AnnotationBundle:
        """Load native annotations and return a canonical bundle."""
        adapter = self.get_adapter(dataset_id)
        root = raw_root if raw_root is not None else self.resolve_raw_root(dataset_id)
        return adapter.load(root, annotation_path=annotation_path)

    def load_from_path(self, dataset_id: str, path: Path) -> AnnotationBundle:
        """Parse a specific native annotation path with the dataset adapter."""
        return self.get_adapter(dataset_id).load_from_path(path)
