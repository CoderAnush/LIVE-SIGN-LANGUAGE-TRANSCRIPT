"""Feature selection utilities."""

from __future__ import annotations

from signverse.features.models.feature_schema import FeatureSchema
from signverse.features.models.feature_vector import FeatureVector


def select_by_names(vector: FeatureVector, names: list[str]) -> FeatureVector:
    data = vector.as_dict()
    selected_names = [n for n in names if n in data]
    return FeatureVector(
        names=selected_names,
        values=[data[n] for n in selected_names],
    )


def select_by_prefix(vector: FeatureVector, prefix: str) -> FeatureVector:
    names = [n for n in vector.names if n.startswith(prefix)]
    return select_by_names(vector, names)


def select_schema_subset(schema: FeatureSchema, names: list[str]) -> FeatureSchema:
    allow = set(names)
    return FeatureSchema(
        schema_version=schema.schema_version,
        features=[f for f in schema.features if f.name in allow],
    )
