# Geometry Architecture

```text
HolisticLandmarks
      │
      ▼
 calculators/ (angles, vectors, distances, orientation, handedness, symmetry, kinematics*)
      │
      ▼
 GeometryEngine → SkeletonGeometry
      │
      ├── normalization (scale / origin-relative)
      ├── statistics
      ├── validator
      └── exporter
```

\*Kinematics module is **static relationships only** (relative coordinates) — no temporal ∂/∂t.

MediaPipe is never imported here. Input is perception-canonical only.
