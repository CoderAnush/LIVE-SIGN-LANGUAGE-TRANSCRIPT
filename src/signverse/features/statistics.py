"""Feature statistics computation."""

from __future__ import annotations

import math

from signverse.features.models.feature_statistics import FeatureStatistics
from signverse.features.models.feature_vector import FeatureVector
from signverse.features.utils import is_finite


def compute_feature_statistics(vector: FeatureVector) -> FeatureStatistics:
    values = vector.values
    nan_count = 0
    inf_count = 0
    finite: list[float] = []
    for v in values:
        if math.isnan(v):
            nan_count += 1
        elif math.isinf(v):
            inf_count += 1
        elif is_finite(v):
            finite.append(v)
    if not finite:
        return FeatureStatistics(
            dimension=len(values),
            nan_count=nan_count,
            inf_count=inf_count,
        )
    mean = sum(finite) / len(finite)
    var = sum((v - mean) ** 2 for v in finite) / len(finite)
    return FeatureStatistics(
        dimension=len(values),
        non_zero_count=sum(1 for v in finite if abs(v) > 0.0),
        mean=mean,
        std=math.sqrt(var),
        min_value=min(finite),
        max_value=max(finite),
        nan_count=nan_count,
        inf_count=inf_count,
    )
