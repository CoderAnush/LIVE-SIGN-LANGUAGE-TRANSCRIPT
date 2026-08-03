"""Perception caching (extraction results / metadata; image cache interface only)."""

from __future__ import annotations

from collections import OrderedDict
from typing import Generic, TypeVar

from signverse.perception.exceptions import PerceptionCacheError
from signverse.perception.models.frame_result import FrameLandmarks
from signverse.perception.utils import utc_now

T = TypeVar("T")


class LRUCache(Generic[T]):
    def __init__(self, capacity: int = 256) -> None:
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


class FrameCacheInterface:
    """Reserved raw frame cache — not implemented in Phase 4."""

    def get(self, key: str) -> None:
        return None

    def put(self, key: str, payload: object) -> None:
        raise PerceptionCacheError(
            f"Frame image cache is a Phase 4 interface stub; refused key={key}"
        )

    def clear(self) -> None:
        return None


class DiskCacheHooks:
    def __init__(self, root: str | None = None) -> None:
        self.root = root

    def describe(self) -> dict[str, object]:
        return {"root": self.root, "enabled": self.root is not None}


class PerceptionCache:
    """LRU cache for frame landmark extraction results and metadata strings."""

    def __init__(self, *, capacity: int = 256, disk: DiskCacheHooks | None = None) -> None:
        self.extraction = LRUCache[FrameLandmarks](capacity)
        self.metadata = LRUCache[str](capacity)
        self.frames = FrameCacheInterface()
        self.disk = disk or DiskCacheHooks()
        self.enabled = True
        self._created_at = utc_now()

    def key(self, video_id: str | None, frame_index: int, backend: str) -> str:
        return f"{backend}:{video_id or '-'}:{frame_index}"

    def get_frame(self, key: str) -> FrameLandmarks | None:
        if not self.enabled:
            return None
        return self.extraction.get(key)

    def put_frame(self, key: str, value: FrameLandmarks) -> None:
        if not self.enabled:
            return
        self.extraction.put(key, value)

    def clear(self) -> None:
        self.extraction.clear()
        self.metadata.clear()
        self.frames.clear()
