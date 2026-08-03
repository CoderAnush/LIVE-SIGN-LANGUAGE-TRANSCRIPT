"""Sequence result cache."""

from __future__ import annotations

from collections import OrderedDict
from typing import Generic, TypeVar

from signverse.sequences.models.sequence import TemporalSequence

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

    def clear(self) -> None:
        self._data.clear()

    def __len__(self) -> int:
        return len(self._data)


class SequenceCache:
    def __init__(self, *, capacity: int = 256) -> None:
        self.results = LRUCache[list[TemporalSequence]](capacity)
        self.enabled = True

    def key(self, video_id: str | None, n_frames: int, window_sig: str) -> str:
        return f"{video_id or '-'}:{n_frames}:{window_sig}"

    def get(self, key: str) -> list[TemporalSequence] | None:
        if not self.enabled:
            return None
        return self.results.get(key)

    def put(self, key: str, value: list[TemporalSequence]) -> None:
        if not self.enabled:
            return
        self.results.put(key, value)

    def clear(self) -> None:
        self.results.clear()
