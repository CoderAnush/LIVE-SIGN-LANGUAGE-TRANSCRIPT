"""Smoke tests for Phase 0 foundation."""

from __future__ import annotations

import signverse
from signverse.ports import interfaces as ports


def test_package_version() -> None:
    assert signverse.__version__ == "0.4.0"


def test_ports_are_importable() -> None:
    assert hasattr(ports, "IConfigurationManager")
    assert hasattr(ports, "IContinuousRecognizer")
    assert hasattr(ports, "IMediaSource")
    assert hasattr(ports, "IPerceptionEngine")
    assert hasattr(ports, "ILanguageDecoder")
    assert hasattr(ports, "ISessionRepository")
    assert hasattr(ports, "ITranscriptPublisher")
    assert hasattr(ports, "IModelRegistry")
    assert hasattr(ports, "IMetricsSink")
    assert hasattr(ports, "IClock")
