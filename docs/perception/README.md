# Perception Layer

**Phase:** 4  
**Package:** `signverse.perception`  
**Schema version:** `1.0.0`  
**Package version:** 0.5.0

---

## Purpose

Convert video frames into **canonical landmark objects** only.

```text
VideoReader → FrameIterator / FrameExtractor → LandmarkExtractor → HolisticLandmarks
```

Future phases **must not** call MediaPipe. Use `PerceptionRegistry` / `LandmarkExtractor`.

## Explicit non-goals

- Feature engineering, relative coords, finger angles, distances  
- Velocity / acceleration / temporal windows / sequence builders  
- RNN / LSTM / Attention / CTC / training / inference  

## Docs

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | Layer design |
| [mediapipe.md](mediapipe.md) | MediaPipe isolation |
| [models.md](models.md) | Canonical models |
| [validation.md](validation.md) | Validator |
| [cache.md](cache.md) | Cache |
| [registry.md](registry.md) | Registry |
| [configuration.md](configuration.md) | YAML config |

## CLI

```bash
signverse perception info
signverse perception extract -o out.json -n 5 -b synthetic
signverse perception validate out.json
signverse perception export out.json -o landmarks.csv -f csv
signverse perception inspect -n 1 -b synthetic
```
