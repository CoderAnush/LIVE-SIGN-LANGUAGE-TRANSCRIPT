"""Domain model smoke tests."""

from __future__ import annotations

from signverse.application.session_orchestrator import SessionOrchestrator
from signverse.domain.common import PrivacyMode
from signverse.domain.recognition import GlossToken, RecognitionHypothesis
from signverse.domain.session import SessionState


def test_session_orchestrator_create() -> None:
    orch = SessionOrchestrator()
    session = orch.create_session(language_pack_id="stub-en-asl")
    assert session.state == SessionState.CONNECTING
    assert session.privacy_mode == PrivacyMode.EPHEMERAL
    assert session.language_pack_id == "stub-en-asl"


def test_recognition_hypothesis_partial_default() -> None:
    hyp = RecognitionHypothesis(tokens=(GlossToken(gloss="HELLO", confidence=0.9),))
    assert hyp.is_partial is True
    assert hyp.tokens[0].gloss == "HELLO"
