"""Recognition domain models (idea.md REQ-REC-*)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class GlossToken:
    """Intermediate linguistic unit prior to free-text rendering (D019)."""

    gloss: str
    confidence: float | None = None
    start_ms: int | None = None
    end_ms: int | None = None


@dataclass(frozen=True, slots=True)
class RecognitionHypothesis:
    """Temporal window hypothesis from continuous recognition."""

    tokens: tuple[GlossToken, ...] = field(default_factory=tuple)
    is_partial: bool = True
    window_start_ms: int | None = None
    window_end_ms: int | None = None
    model_version: str | None = None
