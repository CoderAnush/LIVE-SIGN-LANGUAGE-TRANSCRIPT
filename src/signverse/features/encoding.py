"""Encoding helpers for categorical / boolean features."""

from __future__ import annotations

from signverse.features.utils import safe_float


def encode_bool(value: bool | None, *, fill: float = 0.0) -> float:
    if value is None:
        return fill
    return 1.0 if value else 0.0


def encode_enum(value: str | None, categories: list[str], *, fill: float = 0.0) -> float:
    """Simple integer category index encoding."""
    if value is None or value not in categories:
        return fill
    return float(categories.index(value))


def one_hot(value: str | None, categories: list[str], *, fill: float = 0.0) -> list[float]:
    """One-hot interface — returns list of 0/1 (no sklearn dependency)."""
    vec = [fill] * len(categories)
    if value is not None and value in categories:
        vec[categories.index(value)] = 1.0
    return vec


def to_numeric(value: float | int | bool | str | None, *, fill: float = 0.0) -> float:
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return fill
    return safe_float(value, default=fill)
