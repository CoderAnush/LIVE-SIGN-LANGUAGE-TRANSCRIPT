"""Port contracts introduced in Phase 0 (idea.md §9)."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterable, Mapping, Sequence
from datetime import datetime
from typing import Any, Protocol, runtime_checkable
from uuid import UUID

from signverse.domain.media import FramePacket
from signverse.domain.recognition import RecognitionHypothesis
from signverse.domain.session import Session, TranscriptSegment


@runtime_checkable
class IClock(Protocol):
    def now(self) -> datetime:
        """Return timezone-aware UTC time."""


@runtime_checkable
class IConfigurationManager(Protocol):
    def load(self, *, mode: str | None = None) -> Mapping[str, Any]:
        """Load merged configuration for the given mode."""

    def get(self, dotted_key: str, default: Any = None) -> Any:
        """Fetch a nested config value using dotted paths (e.g. 'api.port')."""


@runtime_checkable
class ISessionRepository(Protocol):
    def create(self, session: Session) -> Session: ...

    def get(self, session_id: UUID) -> Session | None: ...

    def save(self, session: Session) -> Session: ...

    def list_active(self) -> Sequence[Session]: ...


@runtime_checkable
class IMediaSource(Protocol):
    def frames(self) -> Iterable[FramePacket]:
        """Synchronous frame iterator (batch / files)."""

    def aframes(self) -> AsyncIterator[FramePacket]:
        """Async frame iterator (live streams)."""


@runtime_checkable
class IPerceptionEngine(Protocol):
    def extract(self, frame: FramePacket) -> Mapping[str, Any]:
        """Return pose/hand/face feature payload for one frame."""


@runtime_checkable
class IContinuousRecognizer(Protocol):
    def recognize(
        self,
        features: Sequence[Mapping[str, Any]],
        *,
        session_id: str,
    ) -> RecognitionHypothesis:
        """Map a temporal feature window to a continuous hypothesis."""


@runtime_checkable
class ILanguageDecoder(Protocol):
    def decode(self, hypothesis: RecognitionHypothesis) -> str:
        """Map gloss/token hypothesis to readable text."""


@runtime_checkable
class ITranscriptPublisher(Protocol):
    def publish(self, session_id: UUID, segment: TranscriptSegment) -> None:
        """Publish partial/final/correction events to listeners."""


@runtime_checkable
class IModelRegistry(Protocol):
    def resolve(self, model_id: str, version: str | None = None) -> Mapping[str, Any]:
        """Resolve model metadata / artifact location (no weights in Phase 0)."""

    def list_models(self) -> Sequence[Mapping[str, Any]]: ...


@runtime_checkable
class IMetricsSink(Protocol):
    def emit(self, name: str, value: float, *, tags: Mapping[str, str] | None = None) -> None:
        """Emit an operational metric sample."""
