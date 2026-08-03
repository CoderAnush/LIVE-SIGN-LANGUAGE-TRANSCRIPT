"""Media domain value objects (idea.md REQ-MED-*)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FramePacket:
    """Timestamped frame reference used by the ingestion path.

    Phase 0: structural only. Payload may be empty; codecs arrive later.
    """

    session_id: str
    sequence: int
    timestamp_ms: int
    width: int | None = None
    height: int | None = None
    # Opaque bytes are optional so domain tests do not require real video
    payload: bytes | None = None


@dataclass(frozen=True, slots=True)
class StreamHealth:
    frames_accepted: int = 0
    frames_dropped: int = 0
    last_timestamp_ms: int | None = None
