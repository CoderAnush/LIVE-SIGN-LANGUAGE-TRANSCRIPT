"""Structured logging factory (PHASE-0)."""

from __future__ import annotations

import logging
import sys
from typing import Any


def configure_logging(
    *,
    level: str = "INFO",
    logger_name: str = "signverse",
    json_logs: bool = False,
) -> logging.Logger:
    """Configure and return the package logger.

    Phase 0 uses a readable console format. JSON transport can be enabled later
    without changing call sites.
    """
    logger = logging.getLogger(logger_name)
    logger.handlers.clear()
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.propagate = False

    handler = logging.StreamHandler(sys.stdout)
    if json_logs:
        # Minimal JSON-ish line; full structlog/json logger can replace later
        formatter = logging.Formatter(
            '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}'
        )
    else:
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def get_logger(name: str | None = None, **_: Any) -> logging.Logger:
    """Return a child logger under the signverse namespace."""
    base = logging.getLogger("signverse")
    if not base.handlers:
        configure_logging()
    if name:
        return base.getChild(name.removeprefix("signverse.").removeprefix("signverse"))
    return base
