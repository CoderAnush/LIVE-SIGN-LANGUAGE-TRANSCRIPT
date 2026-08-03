# Geometry Layer

**Phase:** 5  
**Package:** `signverse.geometry`  
**Schema:** `1.0.0`  
**Version:** 0.6.0

## Purpose

Transform **canonical** `HolisticLandmarks` into **canonical** `SkeletonGeometry`.

Future phases must not recompute angles, distances, orientations, or handedness.

## Non-goals

ML feature vectors · temporal sequences · velocity/acceleration · training · inference

## Pipeline

```text
HolisticLandmarks → GeometryEngine → SkeletonGeometry
```

## CLI

```bash
signverse geometry info
signverse geometry compute -o skeleton.json --synthetic
signverse geometry validate skeleton.json
signverse geometry export skeleton.json -o skeleton.csv -f csv
signverse geometry inspect
```

## Docs

[architecture](architecture.md) · [angles](angles.md) · [vectors](vectors.md) · [orientation](orientation.md) · [normalization](normalization.md) · [validation](validation.md) · [registry](registry.md) · [statistics](statistics.md)
