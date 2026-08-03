"""LSA-T annotations → canonical models."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.annotations.adapters.base import AnnotationAdapter
from signverse.annotations.exceptions import AnnotationAdapterError
from signverse.annotations.models import (
    AnnotationBundle,
    GlossAnnotation,
    SentenceAnnotation,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.utils import optional_str


class LsatAdapter(AnnotationAdapter):
    """Adapter for LSA-T continuous gloss/text annotations (JSON/CSV/TXT)."""

    dataset_id = "lsat"
    dataset_version = "0.1.0"
    display_name = "LSA-T"
    languages = ["lsa"]

    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        return [
            raw_root / "annotations.json",
            raw_root / "annotations" / "annotations.json",
            raw_root / "labels.csv",
            raw_root / "annotations.txt",
            raw_root / "annotations",
        ]

    def load_from_path(self, path: Path) -> AnnotationBundle:
        if path.is_dir():
            for name in ("annotations.json", "labels.csv", "annotations.txt"):
                candidate = path / name
                if candidate.is_file():
                    return self.load_from_path(candidate)
            raise AnnotationAdapterError(f"No LSA-T annotations in directory: {path}")
        suffix = path.suffix.lower()
        if suffix == ".json":
            return self._from_json(path)
        if suffix in {".csv", ".tsv"}:
            return self._from_csv(path)
        if suffix == ".txt":
            return self._from_txt(path)
        raise AnnotationAdapterError(f"Unsupported LSA-T annotation type: {path}")

    def _from_json(self, path: Path) -> AnnotationBundle:
        raw = self.parser.parse_json(path)
        videos: list[VideoAnnotation] = []
        source = str(path)
        items: list[Any]
        if isinstance(raw, list):
            items = raw
        elif isinstance(raw, dict) and isinstance(raw.get("videos"), list):
            items = raw["videos"]
        elif isinstance(raw, dict):
            items = []
            for key, value in raw.items():
                if isinstance(value, dict):
                    items.append({"video_id": key, **value})
                else:
                    items.append({"video_id": key, "text": value})
        else:
            raise AnnotationAdapterError(f"Unrecognized LSA-T JSON: {path}")
        for item in items:
            if isinstance(item, dict):
                video = self._map(item, source=source)
                if video:
                    videos.append(video)
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _from_csv(self, path: Path) -> AnnotationBundle:
        rows = self.parser.parse_csv(path)
        source = str(path)
        videos = [v for row in rows if (v := self._map(row, source=source)) is not None]
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _from_txt(self, path: Path) -> AnnotationBundle:
        """Each non-empty line: video_id<TAB>glosses or video_id<TAB>text."""
        lines = self.parser.parse_txt(path)
        videos: list[VideoAnnotation] = []
        source = str(path)
        for line in lines:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split("\t")
            if len(parts) < 2:
                parts = stripped.split(maxsplit=1)
            if len(parts) < 2:
                continue
            video_id, rest = parts[0], parts[1]
            video = self._map({"video_id": video_id, "gloss": rest, "text": rest}, source=source)
            if video:
                videos.append(video)
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(dataset=dataset, videos=videos, signers=[])

    def _map(self, row: dict[str, Any], *, source: str) -> VideoAnnotation | None:
        video_id = (
            optional_str(row.get("video_id"))
            or optional_str(row.get("id"))
            or optional_str(row.get("name"))
        )
        if not video_id:
            return None
        gloss_field = optional_str(row.get("gloss")) or optional_str(row.get("glosses"))
        text = optional_str(row.get("text")) or optional_str(row.get("translation"))
        if not gloss_field and not text:
            return None
        prov = self.provenance(source)
        glosses: list[GlossAnnotation] = []
        if gloss_field:
            tokens = [t for t in gloss_field.replace(",", " ").split() if t]
            for order, token in enumerate(tokens):
                glosses.append(
                    GlossAnnotation(
                        gloss_id=f"{video_id}:g{order}",
                        provenance=prov,
                        gloss=token,
                        order=order,
                    )
                )
        sentences: list[SentenceAnnotation] = []
        if text or glosses:
            sentences.append(
                SentenceAnnotation(
                    sentence_id=f"{video_id}:sent0",
                    provenance=prov,
                    text=text,
                    gloss_sequence=[g.gloss for g in glosses],
                    language="es",
                )
            )
        video_meta = VideoMetadata(
            video_id=video_id,
            provenance=prov,
            language="lsa",
        )
        return VideoAnnotation(
            video_id=video_id,
            provenance=prov,
            video=video_meta,
            split=optional_str(row.get("split")) or "unknown",
            glosses=glosses,
            sentences=sentences,
            attributes={"native_format": "lsat"},
        )
