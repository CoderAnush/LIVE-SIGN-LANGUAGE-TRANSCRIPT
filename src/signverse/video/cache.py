"""In-memory video caches (reader / metadata). Frame image cache is interface-only."""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from typing import Generic, TypeVar

from signverse.video.constants import DEFAULT_CACHE_CAPACITY, DEFAULT_READER_CACHE_CAPACITY
from signverse.video.exceptions import VideoCacheError
from signverse.video.models import VideoCacheEntry, VideoMetadata
from signverse.video.utils import utc_now

T = TypeVar("T")


class LRUCache(Generic[T]):
    """Simple LRU cache."""

    def __init__(self, capacity: int = DEFAULT_CACHE_CAPACITY) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._data: OrderedDict[str, T] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> T | None:
        if key not in self._data:
            self.misses += 1
            return None
        self.hits += 1
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key: str, value: T) -> None:
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = value
        while len(self._data) > self.capacity:
            self._data.popitem(last=False)

    def invalidate(self, key: str) -> None:
        self._data.pop(key, None)

    def clear(self) -> None:
        self._data.clear()

    def __len__(self) -> int:
        return len(self._data)

    def keys(self) -> list[str]:
        return list(self._data.keys())


class FrameCacheInterface:
    """Reserved frame payload cache interface (no image store in Phase 3)."""

    def get(self, video_id: str, frame_index: int) -> None:
        return None

    def put(self, video_id: str, frame_index: int, payload: object) -> None:
        raise VideoCacheError(
            "Frame image cache is an interface stub in Phase 3; "
            f"refused video_id={video_id} frame={frame_index} type={type(payload)!r}"
        )

    def clear(self) -> None:
        return None


class DiskCacheHooks:
    """Hooks for optional on-disk metadata caches (no image blobs)."""

    def __init__(self, root: Path | None = None) -> None:
        self.root = root

    def metadata_path(self, video_id: str) -> Path | None:
        if self.root is None:
            return None
        return self.root / "video_metadata" / f"{video_id}.json"

    def load_metadata_json(self, video_id: str) -> str | None:
        path = self.metadata_path(video_id)
        if path is None or not path.is_file():
            return None
        return path.read_text(encoding="utf-8")

    def save_metadata_json(self, video_id: str, payload: str) -> Path | None:
        path = self.metadata_path(video_id)
        if path is None:
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")
        return path


class VideoCache:
    """LRU metadata + path resolution cache; reader slots; frame interface stub."""

    def __init__(
        self,
        *,
        metadata_capacity: int = DEFAULT_CACHE_CAPACITY,
        reader_capacity: int = DEFAULT_READER_CACHE_CAPACITY,
        disk: DiskCacheHooks | None = None,
    ) -> None:
        self.metadata = LRUCache[VideoMetadata](metadata_capacity)
        self.paths = LRUCache[str](metadata_capacity)
        self.readers = LRUCache[object](reader_capacity)
        self.frames = FrameCacheInterface()
        self.disk = disk or DiskCacheHooks()
        self._entries: dict[str, VideoCacheEntry] = {}

    def get_metadata(self, video_id: str) -> VideoMetadata | None:
        value = self.metadata.get(video_id)
        if value is not None:
            self._touch(video_id, "metadata")
        return value

    def put_metadata(self, video_id: str, metadata: VideoMetadata) -> None:
        self.metadata.put(video_id, metadata)
        self._entries[f"metadata:{video_id}"] = VideoCacheEntry(
            key=video_id,
            kind="metadata",
            created_at=utc_now(),
            size_hint=metadata.size_bytes,
        )

    def get_path(self, video_id: str) -> str | None:
        return self.paths.get(video_id)

    def put_path(self, video_id: str, path: str) -> None:
        self.paths.put(video_id, path)
        self._entries[f"path:{video_id}"] = VideoCacheEntry(key=video_id, kind="path")

    def get_reader(self, video_id: str) -> object | None:
        return self.readers.get(video_id)

    def put_reader(self, video_id: str, reader: object) -> None:
        self.readers.put(video_id, reader)
        self._entries[f"reader:{video_id}"] = VideoCacheEntry(key=video_id, kind="reader")

    def invalidate(self, video_id: str) -> None:
        self.metadata.invalidate(video_id)
        self.paths.invalidate(video_id)
        self.readers.invalidate(video_id)
        for key in list(self._entries):
            if key.endswith(f":{video_id}"):
                del self._entries[key]

    def clear(self) -> None:
        self.metadata.clear()
        self.paths.clear()
        self.readers.clear()
        self.frames.clear()
        self._entries.clear()

    def entries(self) -> list[VideoCacheEntry]:
        return list(self._entries.values())

    def _touch(self, video_id: str, kind: str) -> None:
        key = f"{kind}:{video_id}"
        entry = self._entries.get(key)
        if entry is not None:
            entry.hits += 1
