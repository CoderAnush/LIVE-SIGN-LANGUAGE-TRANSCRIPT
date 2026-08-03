# Perception Architecture

```text
configs/perception/default.yaml
            │
            ▼
    PerceptionRegistry ──► engines (synthetic | MediaPipe*)
            │
            ▼
    LandmarkExtractor
            │
     ┌──────┴──────┐
     ▼             ▼
 FrameLandmarks  ExtractionResult
     │
     ├── LandmarkValidator
     ├── PerceptionCache
     └── LandmarkExporter (JSON/CSV/Parquet stub)
```

MediaPipe raw result objects never leave `signverse.perception.mediapipe`.
