# Feature Architecture

```text
SkeletonGeometry
      │
      ▼
 extractors (hand/pose/face/body/orientation + symmetry/relative/confidence)
      │
      ▼
 FeatureEngine → normalize → FeatureVector + FeatureSchema
      │
      ├── FeatureValidator
      ├── FeatureCache
      └── FeatureExporter
```

Never imports MediaPipe. Never re-derives landmarks/angles outside geometry.
