# Video Architecture

```text
DatasetRegistry / AnnotationRegistry
              │
              ▼
        VideoDiscovery ──► VideoFile catalog
              │
              ▼
        VideoRegistry ──► VideoCache + VideoIndex
              │
              ▼
        VideoLoader / VideoReader
              │
     ┌────────┼────────┬──────────┐
     ▼        ▼        ▼          ▼
 FrameIterator FrameSampler VideoStream MetadataExtractor
     │
     ▼
 VideoValidator → VideoValidationReport
```

## Backends

| Backend | Role |
|---------|------|
| `FileProbeBackend` | Filesystem meta + declared structure (always available) |
| `SyntheticBackend` | Hermetic tests / known structure without real decode |
| `PyAvBackend` | Optional container probe via `pip install 'signverse[video]'` |

No OpenCV. No MediaPipe. Frame payloads are structural (`FrameInfo`) without color conversion.

## Transform extension points

`Transform` / `TransformPipeline` / `IdentityTransform` / `compose` — interfaces only in Phase 3.
