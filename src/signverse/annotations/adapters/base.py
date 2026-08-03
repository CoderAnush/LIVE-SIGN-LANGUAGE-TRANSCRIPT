"""Base annotation adapter interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from signverse.annotations.exceptions import AnnotationAdapterError
from signverse.annotations.models import (
    AnnotationBundle,
    DatasetMetadata,
    Provenance,
    SplitMetadata,
    VideoAnnotation,
)
from signverse.annotations.parser import AnnotationParser
from signverse.annotations.schema import ANNOTATION_SCHEMA_VERSION
from signverse.annotations.utils import utc_now


class AnnotationAdapter(ABC):
    """Convert one native corpus format into canonical annotation models.

    Adapters are the **only** place allowed to understand dataset-specific layouts.
    Downstream code must consume :class:`AnnotationBundle` / :class:`VideoAnnotation` only.
    """

    dataset_id: str
    dataset_version: str = "0.1.0"
    display_name: str = ""
    languages: list[str] = []

    def __init__(self, parser: AnnotationParser | None = None) -> None:
        self.parser = parser or AnnotationParser()

    def provenance(self, source: str) -> Provenance:
        return Provenance(
            dataset=self.dataset_id,
            version=self.dataset_version,
            schema_version=ANNOTATION_SCHEMA_VERSION,
            source=source,
            timestamp=utc_now(),
        )

    @abstractmethod
    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        """Candidate native annotation files or directories under a dataset raw root."""

    @abstractmethod
    def load_from_path(self, path: Path) -> AnnotationBundle:
        """Parse a native annotation file/tree into a canonical bundle."""

    def load(self, raw_root: Path, *, annotation_path: Path | None = None) -> AnnotationBundle:
        """Load annotations from an explicit path or the first existing default path."""
        if annotation_path is not None:
            return self.load_from_path(annotation_path)
        candidates = self.default_annotation_paths(raw_root)
        existing_files = [p for p in candidates if p.is_file()]
        if existing_files:
            return self.load_from_path(existing_files[0])
        existing_dirs = [p for p in candidates if p.is_dir()]
        if existing_dirs:
            return self.load_from_path(existing_dirs[0])
        tried = ", ".join(str(p) for p in candidates) or "(none)"
        raise AnnotationAdapterError(
            f"No native annotation files found for {self.dataset_id} under {raw_root}. "
            f"Tried: {tried}"
        )

    def build_dataset_metadata(
        self,
        videos: list[VideoAnnotation],
        *,
        source: str = "adapter_summary",
    ) -> DatasetMetadata:
        splits: dict[str, list[str]] = {}
        for video in videos:
            key = str(video.split)
            splits.setdefault(key, []).append(video.video_id)
        split_models = [
            SplitMetadata(
                split=name,
                provenance=self.provenance(f"split:{name}"),
                video_ids=ids,
            )
            for name, ids in sorted(splits.items())
        ]
        return DatasetMetadata(
            dataset_id=self.dataset_id,
            provenance=self.provenance(source),
            display_name=self.display_name or self.dataset_id,
            languages=list(self.languages),
            splits=split_models,
            video_count=len(videos),
        )
