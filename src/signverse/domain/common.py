"""Shared domain primitives."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Generic, TypeVar

T = TypeVar("T")
E = TypeVar("E")


class SignVerseError(Exception):
    """Base error for domain and application failures."""

    def __init__(self, message: str, *, code: str = "signverse_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class ConfigurationError(SignVerseError):
    """Raised when configuration cannot be loaded or is invalid."""

    def __init__(self, message: str) -> None:
        super().__init__(message, code="configuration_error")


class NotImplementedPortError(SignVerseError):
    """Raised when a port has no concrete adapter yet (expected in early phases)."""

    def __init__(self, port_name: str) -> None:
        super().__init__(
            f"Port '{port_name}' has no implementation in this phase",
            code="port_not_implemented",
        )
        self.port_name = port_name


@dataclass(frozen=True, slots=True)
class Result(Generic[T, E]):
    """Simple success/failure container without external dependencies."""

    ok: bool
    value: T | None = None
    error: E | None = None

    @classmethod
    def success(cls, value: T) -> Result[T, E]:
        return cls(ok=True, value=value, error=None)

    @classmethod
    def failure(cls, error: E) -> Result[T, E]:
        return cls(ok=False, value=None, error=error)


class PrivacyMode(StrEnum):
    """Session media retention policy (idea.md REQ-SEC-001)."""

    EPHEMERAL = "ephemeral"
    RETAINED = "retained"
