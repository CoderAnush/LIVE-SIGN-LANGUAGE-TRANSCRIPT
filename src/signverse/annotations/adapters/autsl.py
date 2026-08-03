"""AUTSL annotations → canonical models."""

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


class AutslAdapter(AnnotationAdapter):
    """Adapter for AUTSL train/val CSV or JSON label lists."""

    dataset_id = "autsl"
    dataset_version = "0.1.0"
    display_name = "AUTSL"
    languages = ["tid"]

    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        return [
            raw_root / "train_labels.csv",
            raw_root / "val_labels.csv",
            raw_root / "annotations" / "train_labels.csv",
            raw_root / "labels.csv",
            raw_root / "annotations.json",
            raw_root / "annotations",
        ]

    def load_from_path(self, path: Path) -> AnnotationBundle:
        if path.is_dir():
            videos: list[VideoAnnotation] = []
            for csv_path in sorted(path.glob("*.csv")):
                partial = self._load_csv(csv_path)
                videos.extend(partial.videos)
            if videos:
                dataset = self.build_dataset_metadata(videos, source=str(path))
                return AnnotationBundle(dataset=dataset, videos=videos, signers=[])
            for json_path in sorted(path.glob("*.json")):
                return self._load_json(json_path)
            raise AnnotationAdapterError(f"No AUTSL labels in directory: {path}")
        if path.suffix.lower() == ".json":
            return self._load_json(path)
        if path.suffix.lower() in {".csv", ".tsv"}:
            return self._load_csv(path)
        raise AnnotationAdapterError(f"Unsupported AUTSL annotation type: {path}")

    def _load_csv(self, path: Path) -> AnnotationBundle:
        rows = self.parser.parse_csv(path)
        videos = []
        source = str(path)
        name_lower = path.name.lower()
        if "train" in name_lower:
            split = "train"
        elif "val" in name_lower:
            split = "val"
        else:
            split = "unknown"
        for row in rows:
            video = self._map_row(row, source=source, default_split=split)
            if video:
                videos.append(video)
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _load_json(self, path: Path) -> AnnotationBundle:
        raw = self.parser.parse_json(path)
        videos: list[VideoAnnotation] = []
        source = str(path)
        if isinstance(raw, list):
            for item in raw:
                if isinstance(item, dict):
                    video = self._map_row(item, source=source)
                    if video:
                        videos.append(video)
        elif isinstance(raw, dict):
            for key, value in raw.items():
                payload: dict[str, Any]
                if isinstance(value, dict):
                    payload = {"video_id": key, **value}
                else:
                    payload = {"video_id": key, "label": value}
                video = self._map_row(payload, source=source)
                if video:
                    videos.append(video)
        else:
            raise AnnotationAdapterError(f"Unrecognized AUTSL JSON: {path}")
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _map_row(
        self,
        row: dict[str, Any],
        *,
        source: str,
        default_split: str = "unknown",
    ) -> VideoAnnotation | None:
        video_id = (
            optional_str(row.get("video_id"))
            or optional_str(row.get("sample"))
            or optional_str(row.get("id"))
            or optional_str(row.get("filename"))
        )
        label = (
            optional_str(row.get("label"))
            or optional_str(row.get("class_id"))
            or optional_str(row.get("gloss"))
            or optional_str(row.get("ClassId"))
        )
        if not video_id or not label:
            return None
        prov = self.provenance(source)
        video_meta = VideoMetadata(
            video_id=video_id,
            provenance=prov,
            language="tid",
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
            split=optional_str(row.get("split")) or default_split,
            glosses=[gloss],
            attributes={"native_format": "autsl"},
        )
