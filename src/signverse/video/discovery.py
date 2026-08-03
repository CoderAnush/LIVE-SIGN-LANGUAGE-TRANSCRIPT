"""Discover videos from datasets and annotations."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from signverse.video.constants import DEFAULT_VIDEO_EXTENSIONS
from signverse.video.models import VideoFile
from signverse.video.utils import ensure_path, is_video_file

if TYPE_CHECKING:
    from signverse.annotations.registry import AnnotationRegistry
    from signverse.data.registry import DatasetRegistry


class VideoDiscovery:
    """Build unified video lookup candidates from datasets / annotations / trees."""

    def __init__(
        self,
        *,
        dataset_registry: DatasetRegistry | None = None,
        annotation_registry: AnnotationRegistry | None = None,
        extensions: tuple[str, ...] = DEFAULT_VIDEO_EXTENSIONS,
    ) -> None:
        self.dataset_registry = dataset_registry
        self.annotation_registry = annotation_registry
        self.extensions = extensions

    def scan_directory(
        self,
        root: Path | str,
        *,
        dataset_id: str | None = None,
    ) -> list[VideoFile]:
        base = ensure_path(root)
        if not base.is_dir():
            return []
        found: list[VideoFile] = []
        for path in sorted(base.rglob("*")):
            if not is_video_file(path, extensions=self.extensions):
                continue
            relative = path.relative_to(base).as_posix()
            video_id = path.stem
            found.append(
                VideoFile(
                    video_id=video_id,
                    path=str(path),
                    dataset_id=dataset_id,
                    attributes={"relative_path": relative},
                )
            )
        return found

    def from_dataset(self, dataset_id: str) -> list[VideoFile]:
        if self.dataset_registry is None:
            from signverse.data.paths import DataPaths
            from signverse.data.registry import DatasetRegistry

            registry = DatasetRegistry(paths=DataPaths())
        else:
            registry = self.dataset_registry
        root = registry.locate(dataset_id)
        return self.scan_directory(root, dataset_id=dataset_id)

    def from_annotations(
        self,
        dataset_id: str,
        *,
        raw_root: Path | None = None,
        annotation_path: Path | None = None,
        resolve_paths: bool = True,
    ) -> list[VideoFile]:
        if self.annotation_registry is None:
            from signverse.annotations.registry import AnnotationRegistry

            ann = AnnotationRegistry(
                dataset_registry=self.dataset_registry,
            )
        else:
            ann = self.annotation_registry

        try:
            bundle = ann.load(
                dataset_id,
                raw_root=raw_root,
                annotation_path=annotation_path,
            )
        except Exception:
            return []

        root = raw_root
        if root is None and self.dataset_registry is not None:
            try:
                root = self.dataset_registry.locate(dataset_id)
            except Exception:
                root = None

        videos: list[VideoFile] = []
        for item in bundle.videos:
            path_hint = item.video.uri
            resolved: str | None = None
            if path_hint:
                candidate = Path(path_hint)
                if candidate.is_file():
                    resolved = str(candidate.resolve())
                elif root is not None:
                    joined = (root / path_hint).resolve()
                    if joined.is_file():
                        resolved = str(joined)
            if resolved is None and resolve_paths and root is not None:
                # Try common layout: */video_id.*
                matches = list(root.rglob(f"{item.video_id}.*"))
                video_matches = [
                    p for p in matches if is_video_file(p, extensions=self.extensions)
                ]
                if video_matches:
                    resolved = str(video_matches[0].resolve())
            videos.append(
                VideoFile(
                    video_id=item.video_id,
                    path=resolved or path_hint or item.video_id,
                    dataset_id=dataset_id,
                    split=str(item.split) if item.split is not None else None,
                    signer_id=item.signer.signer_id if item.signer else None,
                    class_label=item.glosses[0].gloss if item.glosses else None,
                    uri=path_hint,
                    attributes={"from_annotations": True, "path_resolved": bool(resolved)},
                )
            )
        return videos

    def unified(
        self,
        dataset_id: str,
        *,
        annotation_path: Path | None = None,
    ) -> list[VideoFile]:
        """Merge annotation-driven rows with filesystem discoveries (annotation wins on ID)."""
        by_id: dict[str, VideoFile] = {}
        for video in self.from_dataset(dataset_id):
            by_id[video.video_id] = video
        for video in self.from_annotations(dataset_id, annotation_path=annotation_path):
            existing = by_id.get(video.video_id)
            if existing is None:
                by_id[video.video_id] = video
            else:
                # Prefer resolved filesystem path when annotations lack file path.
                path = video.path if Path(video.path).is_file() else existing.path
                by_id[video.video_id] = video.model_copy(
                    update={
                        "path": path,
                        "attributes": {**existing.attributes, **video.attributes},
                    }
                )
        return sorted(by_id.values(), key=lambda v: v.video_id)
