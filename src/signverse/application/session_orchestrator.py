"""Application services — orchestrators (stubs in Phase 0)."""

from __future__ import annotations

from uuid import UUID

from signverse.domain.common import NotImplementedPortError, PrivacyMode
from signverse.domain.session import Session, SessionState
from signverse.ports.interfaces import ISessionRepository


class SessionOrchestrator:
    """Creates and transitions sessions. Persistence is injected via ports."""

    def __init__(self, sessions: ISessionRepository | None = None) -> None:
        self._sessions = sessions

    def create_session(
        self,
        *,
        language_pack_id: str,
        privacy_mode: PrivacyMode = PrivacyMode.EPHEMERAL,
    ) -> Session:
        session = Session(
            language_pack_id=language_pack_id,
            privacy_mode=privacy_mode,
            state=SessionState.CONNECTING,
        )
        if self._sessions is None:
            # Phase 0: allow pure domain create without persistence
            return session
        return self._sessions.create(session)

    def start_session(self, session_id: UUID) -> Session:
        if self._sessions is None:
            raise NotImplementedPortError("ISessionRepository")
        session = self._sessions.get(session_id)
        if session is None:
            raise KeyError(f"Session not found: {session_id}")
        session.mark_active()
        return self._sessions.save(session)
