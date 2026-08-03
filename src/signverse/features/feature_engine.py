"""Core feature extraction engine (static frame features only)."""

from __future__ import annotations

from signverse.features.config import FeatureConfig
from signverse.features.extractors.body_features import extract_body_features
from signverse.features.extractors.face_features import extract_face_features
from signverse.features.extractors.hand_features import extract_hand_features
from signverse.features.extractors.orientation_features import extract_orientation_features
from signverse.features.extractors.pose_features import extract_pose_features
from signverse.features.models.feature_metadata import FeatureMetadata
from signverse.features.models.feature_schema import FeatureSchema, FeatureSpec
from signverse.features.models.feature_vector import FeatureVector
from signverse.features.models.frame_features import FrameFeatures
from signverse.features.normalization import apply_normalization
from signverse.features.statistics import compute_feature_statistics
from signverse.features.types import FeatureGroup
from signverse.features.utils import safe_float
from signverse.geometry.models.geometry import SkeletonGeometry


class FeatureEngine:
    """SkeletonGeometry → FrameFeatures (no temporal features)."""

    def __init__(self, config: FeatureConfig | None = None) -> None:
        self.config = config or FeatureConfig()

    def compute(self, skeleton: SkeletonGeometry) -> FrameFeatures:
        fill = self.config.fill_missing
        pairs: list[tuple[str, float]] = []
        specs: list[FeatureSpec] = []
        groups: dict[str, list[str]] = {}

        def add(
            extracted: tuple[list[tuple[str, float]], list[FeatureSpec]],
            group_key: str,
        ) -> None:
            local_pairs, local_specs = extracted
            pairs.extend(local_pairs)
            specs.extend(local_specs)
            groups[group_key] = [n for n, _ in local_pairs]

        if self.config.include_hands:
            add(extract_hand_features(skeleton, fill=fill), FeatureGroup.HAND.value)
        if self.config.include_pose:
            add(extract_pose_features(skeleton, fill=fill), FeatureGroup.POSE.value)
        if self.config.include_face:
            add(extract_face_features(skeleton, fill=fill), FeatureGroup.FACE.value)
        if self.config.include_body:
            add(extract_body_features(skeleton, fill=fill), FeatureGroup.BODY.value)
        if self.config.include_orientation:
            add(
                extract_orientation_features(skeleton, fill=fill),
                FeatureGroup.ORIENTATION.value,
            )
        if self.config.include_symmetry:
            pairs.append(("symmetry_score", safe_float(skeleton.symmetry_score, default=fill)))
            specs.append(
                FeatureSpec(
                    name="symmetry_score",
                    description="Left/right symmetry score from geometry",
                    group=FeatureGroup.SYMMETRY,
                    source_geometry="symmetry_score",
                    range_min=0.0,
                    range_max=1.0,
                )
            )
            groups[FeatureGroup.SYMMETRY.value] = ["symmetry_score"]
        if self.config.include_confidence:
            pairs.append(
                (
                    "visibility_mean",
                    safe_float(skeleton.statistics.landmark_visibility_mean, default=fill),
                )
            )
            pairs.append(
                (
                    "visibility_min",
                    safe_float(skeleton.statistics.landmark_visibility_min, default=fill),
                )
            )
            pairs.append(
                (
                    "completeness_ratio",
                    safe_float(skeleton.statistics.completeness_ratio, default=fill),
                )
            )
            conf_specs = [
                FeatureSpec(
                    name="visibility_mean",
                    description="Mean landmark visibility from geometry stats",
                    group=FeatureGroup.VISIBILITY,
                    source_geometry="statistics",
                ),
                FeatureSpec(
                    name="visibility_min",
                    description="Min landmark visibility from geometry stats",
                    group=FeatureGroup.VISIBILITY,
                    source_geometry="statistics",
                ),
                FeatureSpec(
                    name="completeness_ratio",
                    description="Geometry channel completeness",
                    group=FeatureGroup.CONFIDENCE,
                    source_geometry="statistics",
                    range_min=0.0,
                    range_max=1.0,
                ),
            ]
            specs.extend(conf_specs)
            groups[FeatureGroup.CONFIDENCE.value] = [s.name for s in conf_specs]
        if self.config.include_relative:
            # Wrist-relative coordinate summary: first 3 axes if present
            rel = skeleton.left_hand.relative_points
            if rel:
                pairs.append(("rel_left_mean_x", sum(p.x for p in rel) / len(rel)))
                pairs.append(("rel_left_mean_y", sum(p.y for p in rel) / len(rel)))
                pairs.append(("rel_left_mean_z", sum(p.z for p in rel) / len(rel)))
            else:
                pairs.extend(
                    [
                        ("rel_left_mean_x", fill),
                        ("rel_left_mean_y", fill),
                        ("rel_left_mean_z", fill),
                    ]
                )
            rel_specs = [
                FeatureSpec(
                    name="rel_left_mean_x",
                    description="Mean left-hand relative x",
                    group=FeatureGroup.RELATIVE,
                    source_geometry="left_hand.relative_points",
                ),
                FeatureSpec(
                    name="rel_left_mean_y",
                    description="Mean left-hand relative y",
                    group=FeatureGroup.RELATIVE,
                    source_geometry="left_hand.relative_points",
                ),
                FeatureSpec(
                    name="rel_left_mean_z",
                    description="Mean left-hand relative z",
                    group=FeatureGroup.RELATIVE,
                    source_geometry="left_hand.relative_points",
                ),
            ]
            specs.extend(rel_specs)
            groups[FeatureGroup.RELATIVE.value] = [s.name for s in rel_specs]

        # De-dupe names while preserving order (last wins for safety)
        ordered: list[str] = []
        value_map: dict[str, float] = {}
        for name, value in pairs:
            if name not in value_map:
                ordered.append(name)
            value_map[name] = value
        values = [value_map[n] for n in ordered]
        values = apply_normalization(
            values,
            self.config.normalization,
            minmax_min=self.config.minmax_min,
            minmax_max=self.config.minmax_max,
            zscore_eps=self.config.zscore_eps,
            scale_factor=self.config.scale_factor,
        )
        # Align specs to ordered names (unique)
        spec_map = {s.name: s for s in specs}
        aligned_specs = [spec_map[n] for n in ordered if n in spec_map]
        # Ensure every vector dim has a schema entry
        for n in ordered:
            if n not in spec_map:
                aligned_specs.append(
                    FeatureSpec(name=n, description=n, group=FeatureGroup.BODY, source_geometry="")
                )

        vector = FeatureVector(names=ordered, values=values)
        schema = FeatureSchema(features=aligned_specs)
        metadata = FeatureMetadata(
            frame_index=skeleton.frame_index,
            video_id=skeleton.video_id,
            dimension=vector.dimension(),
            normalization=self.config.normalization,
            geometry_schema_version=skeleton.schema_version,
        )
        return FrameFeatures(
            vector=vector,
            feature_schema=schema,
            metadata=metadata,
            statistics=compute_feature_statistics(vector),
            groups=groups,
        )
