"""Feature value scaling helpers."""

from __future__ import annotations

from signverse.features.constants import MISSING_VALUE
from signverse.features.utils import safe_float


def scale_values(values: list[float], factor: float) -> list[float]:
    return [v * factor for v in values]


def clip_values(values: list[float], lo: float, hi: float) -> list[float]:
    return [min(hi, max(lo, v)) for v in values]


def fill_missing(values: list[float | None], fill: float = MISSING_VALUE) -> list[float]:
    return [fill if v is None else safe_float(v, default=fill) for v in values]
