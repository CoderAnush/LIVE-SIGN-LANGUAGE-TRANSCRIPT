# Feature Engineering

**Phase:** 6  
**Package:** `signverse.features`  
**Version:** 0.7.0  
**Schema:** `1.0.0`

## Purpose

Transform **SkeletonGeometry** into static **FrameFeatures** for later ML.

```text
SkeletonGeometry → FeatureEngine → FrameFeatures
```

No temporal windows, sequences, or models.

## CLI

```bash
signverse features info
signverse features compute -o frame.json --synthetic
signverse features validate frame.json
signverse features export frame.json -o frame.csv -f csv
signverse features inspect
```

## Docs

[architecture](architecture.md) · [schemas](schemas.md) · [extractors](extractors.md) · [normalization](normalization.md) · [validation](validation.md)
