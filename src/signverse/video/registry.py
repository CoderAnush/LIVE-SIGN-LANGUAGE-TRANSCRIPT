"""Video registry — locate, register, cache, discover, index."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from signverse.video.backends import SyntheticBackend, VideoBackend
from signverse.video.cache import VideoCache
from signverse.video.discovery import VideoDiscovery
from signverse.video.exceptions import VideoNotFoundError
from signverse.video.indexing import VideoIndexBuilder
from signverse.video.metadata import MetadataExtractor
from signverse.video.models import VideoFile, VideoIndex, VideoMetadata
from signverse.video.reader import VideoReader
from signverse.video.validator import VideoValidator

if TYPE_CHECKING:
    from signverse.annotations.registry import AnnotationRegistry
    from signverse.data.paths import DataPaths
    from signverse.data.registry import DatasetRegistry


class VideoRegistry:
    """Enterprise video catalog. Future phases open media only through this facade."""

    def __init__(
        self,
        *,
        dataset_registry: DatasetRegistry | None = None,
        annotation_registry: AnnotationRegistry | None = None,
        paths: DataPaths | None = None,
        cache: VideoCache | None = None,
        extractor: MetadataExtractor | None = None,
        prefer_pyav: bool = True,
    ) -> None:
        self.dataset_registry = dataset_registry
        self.annotation_registry = annotation_registry
        self.paths = paths
        self.cache = cache or VideoCache()
        self.extractor = extractor or MetadataExtractor(prefer_pyav=prefer_pyav)
        self.prefer_pyav = prefer_pyav
        self._videos: dict[str, VideoFile] = {}
        self._backends: dict[str, VideoBackend] = {}
        self._index = VideoIndexBuilder()
        self.discovery = VideoDiscovery(
            dataset_registry=dataset_registry,
            annotation_registry=annotation_registry,
        )
        self.validator = VideoValidator(extractor=self.extractor)

    def register(
        self,
        video: VideoFile,
        *,
        backend: VideoBackend | None = None,
        probe: bool = False,
    ) -> VideoFile:
        self._videos[video.video_id] = video
        self.cache.put_path(video.video_id, video.path)
        if backend is not None:
            self._backends[video.video_id] = backend
        if probe and Path(video.path).is_file():
            meta = self.metadata(video.video_id)
            self._index.add_from_metadata(
                meta,
                dataset_id=video.dataset_id,
                split=video.split,
                signer_id=video.signer_id,
                class_label=video.class_label,
            )
        else:
            self._index.add(
                self._entry_from_file(video),
            )
        return video

    def register_path(
        self,
        path: Path | str,
        *,
        video_id: str | None = None,
        dataset_id: str | None = None,
        backend: VideoBackend | None = None,
        probe: bool = False,
        **attrs: object,
    ) -> VideoFile:
        resolved = Path(path)
        vid = video_id or resolved.stem
        video = VideoFile(
            video_id=vid,
            path=str(resolved.resolve()) if resolved.exists() else str(resolved),
            dataset_id=dataset_id,
            attributes={k: v for k, v in attrs.items()},
        )
        return self.register(video, backend=backend, probe=probe)

    def unregister(self, video_id: str) -> None:
        self._videos.pop(video_id, None)
        self._backends.pop(video_id, None)
        self.cache.invalidate(video_id)
        # rebuild index without removed id
        remaining = list(self._videos.values())
        self._index.clear()
        for video in remaining:
            self._index.add(self._entry_from_file(video))

    def is_registered(self, video_id: str) -> bool:
        return video_id in self._videos

    def list_ids(self) -> list[str]:
        return sorted(self._videos)

    def list_videos(self) -> list[VideoFile]:
        return [self._videos[i] for i in self.list_ids()]

    def get(self, video_id: str) -> VideoFile:
        try:
            return self._videos[video_id]
        except KeyError as exc:
            raise VideoNotFoundError(video_id) from exc

    def locate(self, video_id: str) -> Path:
        video = self.get(video_id)
        cached = self.cache.get_path(video_id)
        return Path(cached or video.path)

    def backend_for(self, video_id: str) -> VideoBackend | None:
        return self._backends.get(video_id)

    def metadata(self, video_id: str, *, force: bool = False) -> VideoMetadata:
        if not force:
            cached = self.cache.get_metadata(video_id)
            if cached is not None:
                return cached
        video = self.get(video_id)
        backend = self._backends.get(video_id)
        if backend is not None:
            owned_open = not backend.is_open()
            if owned_open:
                backend.open(Path(video.path))
            try:
                meta = backend.probe()
            finally:
                if owned_open:
                    backend.close()
        else:
            meta = self.extractor.extract(
                video.path,
                video_id=video.video_id,
            )
        meta = meta.model_copy(
            update={
                "video_id": video.video_id,
                "dataset_id": video.dataset_id,
            }
        )
        self.cache.put_metadata(video_id, meta)
        return meta

    def open_reader(self, video_id: str) -> VideoReader:
        video = self.get(video_id)
        backend = self._backends.get(video_id)
        reader = VideoReader(
            video.path,
            video_id=video.video_id,
            backend=backend,
            prefer_pyav=self.prefer_pyav,
        )
        reader.open()
        self.cache.put_reader(video_id, reader)
        return reader

    def discover(self, dataset_id: str, *, register: bool = True) -> list[VideoFile]:
        found = self.discovery.unified(dataset_id)
        if register:
            for video in found:
                # Prefer synthetic only if already mapped
                self.register(video, probe=False)
        return found

    def build_index(self, *, probe: bool = False) -> VideoIndex:
        self._index.clear()
        for video in self.list_videos():
            if probe and Path(video.path).is_file():
                try:
                    meta = self.metadata(video.video_id)
                    self._index.add_from_metadata(
                        meta,
                        dataset_id=video.dataset_id,
                        split=video.split,
                        signer_id=video.signer_id,
                        class_label=video.class_label,
                    )
                    continue
                except Exception:
                    pass
            self._index.add(self._entry_from_file(video))
        return self._index.build()

    def index(self) -> VideoIndexBuilder:
        return self._index

    def attach_synthetic(
        self,
        video_id: str,
        *,
        frame_count: int = 30,
        fps: float = 30.0,
        width: int = 64,
        height: int = 64,
    ) -> SyntheticBackend:
        """Attach a synthetic backend for declared media (tests / hermetic runs)."""
        video = self.get(video_id)
        backend = SyntheticBackend(
            video_id=video_id,
            frame_count=frame_count,
            fps=fps,
            width=width,
            height=height,
            path=Path(video.path),
        )
        self._backends[video_id] = backend
        return backend

    def _entry_from_file(self, video: VideoFile):
        from signverse.video.models import VideoIndexEntry

        return VideoIndexEntry(
            video_id=video.video_id,
            path=video.path,
            dataset_id=video.dataset_id,
            split=video.split,
            signer_id=video.signer_id,
            class_label=video.class_label,
            attributes=dict(video.attributes),
        )
