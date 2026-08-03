"""Searchable video index."""

from __future__ import annotations

from signverse.video.models import VideoIndex, VideoIndexEntry, VideoMetadata
from signverse.video.utils import utc_now


class VideoIndexBuilder:
    """Build and query a :class:`VideoIndex`."""

    def __init__(self) -> None:
        self._entries: dict[str, VideoIndexEntry] = {}

    def clear(self) -> None:
        self._entries.clear()

    def add(self, entry: VideoIndexEntry) -> None:
        self._entries[entry.video_id] = entry

    def add_from_metadata(
        self,
        metadata: VideoMetadata,
        *,
        dataset_id: str | None = None,
        split: str | None = None,
        signer_id: str | None = None,
        class_label: str | None = None,
    ) -> VideoIndexEntry:
        entry = VideoIndexEntry(
            video_id=metadata.video_id,
            path=metadata.path,
            dataset_id=dataset_id or metadata.dataset_id,
            split=split,
            signer_id=signer_id,
            class_label=class_label,
            duration_sec=metadata.duration_sec,
            fps=metadata.fps,
            frame_count=metadata.frame_count,
            width=metadata.width,
            height=metadata.height,
            attributes=dict(metadata.attributes),
        )
        self.add(entry)
        return entry

    def build(self) -> VideoIndex:
        return VideoIndex(
            entries=sorted(self._entries.values(), key=lambda e: e.video_id),
            built_at=utc_now(),
        )

    def get(self, video_id: str) -> VideoIndexEntry | None:
        return self._entries.get(video_id)

    def by_id(self, video_id: str) -> VideoIndexEntry | None:
        return self.get(video_id)

    def by_signer(self, signer_id: str) -> list[VideoIndexEntry]:
        return [e for e in self._entries.values() if e.signer_id == signer_id]

    def by_split(self, split: str) -> list[VideoIndexEntry]:
        return [e for e in self._entries.values() if e.split == split]

    def by_dataset(self, dataset_id: str) -> list[VideoIndexEntry]:
        return [e for e in self._entries.values() if e.dataset_id == dataset_id]

    def by_class(self, class_label: str) -> list[VideoIndexEntry]:
        return [e for e in self._entries.values() if e.class_label == class_label]

    def by_duration(
        self,
        *,
        min_sec: float | None = None,
        max_sec: float | None = None,
    ) -> list[VideoIndexEntry]:
        results: list[VideoIndexEntry] = []
        for entry in self._entries.values():
            if entry.duration_sec is None:
                continue
            if min_sec is not None and entry.duration_sec < min_sec:
                continue
            if max_sec is not None and entry.duration_sec > max_sec:
                continue
            results.append(entry)
        return sorted(results, key=lambda e: e.video_id)

    def by_metadata(self, **filters: object) -> list[VideoIndexEntry]:
        """Filter entries by exact attribute equality (known fields or attributes)."""
        results: list[VideoIndexEntry] = []
        for entry in self._entries.values():
            data = entry.model_dump()
            ok = True
            for key, expected in filters.items():
                if key in data:
                    if data[key] != expected:
                        ok = False
                        break
                elif entry.attributes.get(key) != expected:
                    ok = False
                    break
            if ok:
                results.append(entry)
        return sorted(results, key=lambda e: e.video_id)
