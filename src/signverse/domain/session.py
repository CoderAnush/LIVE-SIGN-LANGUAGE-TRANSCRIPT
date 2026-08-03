"""Session and transcript domain models (idea.md REQ-SES-*)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from signverse.domain.common import PrivacyMode


class SessionState(StrEnum):
    CONNECTING = "connecting"
    ACTIVE = "active"
    PAUSED = "paused"
    ENDING = "ending"
    CLOSED = "closed"


class TranscriptEventKind(StrEnum):
    PARTIAL = "partial"
    FINAL = "final"
    CORRECTION = "correction"


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(slots=True)
class TranscriptSegment:
    """A committed or live transcript unit."""

    text: str
    kind: TranscriptEventKind
    confidence: float | None = None
    start_ms: int | None = None
    end_ms: int | None = None
    sequence: int = 0


@dataclass(slots=True)
class Session:
    """Realtime transcription unit bound to a client stream."""

    language_pack_id: str
    privacy_mode: PrivacyMode = PrivacyMode.EPHEMERAL
    id: UUID = field(default_factory=uuid4)
    state: SessionState = SessionState.CONNECTING
    created_at: datetime = field(default_factory=utc_now)
    partial_text: str = ""
    finals: list[TranscriptSegment] = field(default_factory=list)
    model_version_ids: list[str] = field(default_factory=list)

    def mark_active(self) -> None:
        self.state = SessionState.ACTIVE

    def mark_closed(self) -> None:
        self.state = SessionState.CLOSED
