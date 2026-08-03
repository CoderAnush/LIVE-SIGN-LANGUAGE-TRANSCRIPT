"""Feature normalization methods (configuration-driven)."""

from __future__ import annotations

import math

from signverse.features.types import NormalizationMethod


def apply_normalization(
    values: list[float],
    method: NormalizationMethod | str,
    *,
    minmax_min: float = 0.0,
    minmax_max: float = 1.0,
    zscore_eps: float = 1e-8,
    scale_factor: float = 1.0,
) -> list[float]:
    method = NormalizationMethod(method)
    if method is NormalizationMethod.NONE or not values:
        return list(values)
    if method is NormalizationMethod.SCALE:
        return [v * scale_factor for v in values]
    if method is NormalizationMethod.LENGTH:
        norm = math.sqrt(sum(v * v for v in values))
        if norm < zscore_eps:
            return list(values)
        return [v / norm for v in values]
    if method is NormalizationMethod.MINMAX:
        lo = min(values)
        hi = max(values)
        span = hi - lo
        if span < zscore_eps:
            return [minmax_min] * len(values)
        scale = minmax_max - minmax_min
        return [minmax_min + ((v - lo) / span) * scale for v in values]
    if method is NormalizationMethod.ZSCORE:
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / len(values)
        std = math.sqrt(var)
        if std < zscore_eps:
            return [0.0] * len(values)
        return [(v - mean) / std for v in values]
    return list(values)
