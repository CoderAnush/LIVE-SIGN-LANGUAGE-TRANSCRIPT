"""FastAPI application skeleton (Phase 0 — health only)."""

from __future__ import annotations

from fastapi import FastAPI

from signverse import __version__
from signverse.application.config import ConfigurationManager
from signverse.infrastructure.logging import configure_logging

config = ConfigurationManager()
settings = config.settings()
configure_logging(
    level=settings.logging.level,
    logger_name=settings.logging.logger_name,
    json_logs=settings.logging.json_logs,
)

app = FastAPI(
    title="SignVerse AI",
    description=(
        "Real-Time Continuous Sign Language Transcription Platform. "
        "Phase 0 exposes health only. See idea.md for the full contract surface."
    ),
    version=__version__,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "signverse-api",
        "version": __version__,
        "phase": "0",
    }


@app.get("/ready")
def ready() -> dict[str, str | bool]:
    """Readiness stub — later phases check models/dependencies."""
    return {
        "ready": True,
        "models_loaded": False,
        "note": "Phase 0 foundation only; no models required",
    }
