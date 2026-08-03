# Video Infrastructure

**Phase:** 3  
**Package:** `signverse.video`  
**Schema version:** `1.0.0` (`VIDEO_SCHEMA_VERSION`)  
**Version:** 0.4.0

---

## Purpose

Enterprise video access layer for reading, validating, inspecting, sampling, streaming, and caching video files.

**Future phases must not open dataset videos via raw filesystem paths.** Use:

```text
DatasetRegistry → AnnotationRegistry → VideoRegistry → VideoReader
```

## Explicit non-goals (Phase 3)

- MediaPipe / landmark extraction  
- OpenCV preprocessing / resize / color conversion / augmentation  
- Feature engineering / sequences  
- RNN / LSTM / Attention / CTC / training / inference  
- Live webcam capture  

## Docs

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | Layer design |
| [reader.md](reader.md) | VideoReader |
| [metadata.md](metadata.md) | Metadata probe |
| [validation.md](validation.md) | Validator |
| [streaming.md](streaming.md) | VideoStream |
| [sampling.md](sampling.md) | FrameSampler |
| [cache.md](cache.md) | VideoCache |
| [registry.md](registry.md) | VideoRegistry / discovery / index |

Phase report: [`docs/phases/phase-3.md`](../phases/phase-3.md)

## CLI

```bash
signverse video list --dataset wlasl
signverse video info <id> --path path/to/file.mp4
signverse video validate --path path/to/file.mp4
signverse video metadata path/to/file.mp4
signverse video inspect path/to/file.mp4 --synthetic-frames 30
signverse video sample path/to/file.mp4 --mode every_n --every-n 2
```
