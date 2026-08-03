"""INCLUDE native annotations → canonical models."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.annotations.adapters.base import AnnotationAdapter
from signverse.annotations.exceptions import AnnotationAdapterError
from signverse.annotations.models import (
    AnnotationBundle,
    GlossAnnotation,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.utils import optional_str


class IncludeAdapter(AnnotationAdapter):
    """Adapter for INCLUDE-style JSON/CSV label catalogs."""

    dataset_id = "include"
    dataset_version = "0.1.0"
    display_name = "INCLUDE"
    languages = ["isl"]

    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        return [
            raw_root / "annotations.json",
            raw_root / "labels.json",
            raw_root / "include_labels.json",
            raw_root / "annotations" / "labels.csv",
            raw_root / "labels.csv",
            raw_root / "annotations",
        ]

    def load_from_path(self, path: Path) -> AnnotationBundle:
        if path.is_dir():
            for name in ("annotations.json", "labels.json", "labels.csv"):
                candidate = path / name
                if candidate.is_file():
                    return self.load_from_path(candidate)
            raise AnnotationAdapterError(f"No INCLUDE labels in directory: {path}")

        suffix = path.suffix.lower()
        if suffix == ".json":
            return self._from_json(path)
        if suffix in {".csv", ".tsv"}:
            return self._from_csv(path)
        raise AnnotationAdapterError(f"Unsupported INCLUDE annotation type: {path}")

    def _from_json(self, path: Path) -> AnnotationBundle:
        raw = self.parser.parse_json(path)
        videos: list[VideoAnnotation] = []
        source = str(path)
        if isinstance(raw, list):
            for item in raw:
                if isinstance(item, dict):
                    video = self._row_to_video(item, source=source)
                    if video:
                        videos.append(video)
        elif isinstance(raw, dict):
            # mapping video_id → label or nested
            for key, value in raw.items():
                if isinstance(value, dict):
                    payload = {"video_id": key, **value}
                else:
                    payload = {"video_id": key, "label": value}
                video = self._row_to_video(payload, source=source)
                if video:
                    videos.append(video)
        else:
            raise AnnotationAdapterError(f"Unrecognized INCLUDE JSON structure: {path}")
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _from_csv(self, path: Path) -> AnnotationBundle:
        rows = self.parser.parse_csv(path)
        videos: list[VideoAnnotation] = []
        source = str(path)
        for row in rows:
            video = self._row_to_video(row, source=source)
            if video:
                videos.append(video)
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _row_to_video(self, row: dict[str, Any], *, source: str) -> VideoAnnotation | None:
        video_id = (
            optional_str(row.get("video_id"))
            or optional_str(row.get("id"))
            or optional_str(row.get("filename"))
            or optional_str(row.get("path"))
        )
        label = (
            optional_str(row.get("label"))
            or optional_str(row.get("gloss"))
            or optional_str(row.get("class"))
            or optional_str(row.get("word"))
        )
        if not video_id or not label:
            return None
        prov = self.provenance(source)
        split = optional_str(row.get("split")) or "unknown"
        video_meta = VideoMetadata(
            video_id=video_id,
            provenance=prov,
            uri=optional_str(row.get("path")) or optional_str(row.get("uri")),
            language="isl",
        )
        gloss = GlossAnnotation(
            gloss_id=f"{video_id}:{label}",
            provenance=prov,
            gloss=label,
            order=0,
        )
        return VideoAnnotation(
            video_id=video_id,
            provenance=prov,
            video=video_meta,
            split=split,
            glosses=[gloss],
            attributes={"native_format": "include"},
        )
