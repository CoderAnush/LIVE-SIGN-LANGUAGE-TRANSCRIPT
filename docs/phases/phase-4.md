# Phase 4 — Computer Vision Perception Layer

**Status:** Complete  
**Phase ID:** 4  
**Package version:** 0.5.0  
**Dates:** 2026-08-04  
**Authority:** Implementation brief (Computer Vision Perception Layer) under governance + ADR-002  
**Related:** [docs/perception/](../perception/README.md) · [ROADMAP](../ROADMAP.md) · [CHANGELOG](../../CHANGELOG.md)

---

## 1. Objectives

Build the complete perception layer that converts frames into **canonical landmark objects only**.

- MediaPipe Holistic (+ hands/pose/face adapters) isolated under `mediapipe/`
- Synthetic backend for hermetic CI
- Extractors: single / batch / stream
- Registry, config YAML, cache, validator, exporter
- CLI + docs + tests

**Out of scope:** feature engineering, angles, distances, velocity, sequences, ML, APIs, frontend.

---

## 2. Architecture

```text
VideoReader → FrameExtractor → LandmarkExtractor → HolisticLandmarks
PerceptionRegistry → engines (synthetic | MediaPipe*)
configs/perception/default.yaml
```

---

## 3. Files created

| Area | Paths |
|------|--------|
| Package | `src/signverse/perception/**` |
| Config | `configs/perception/default.yaml` |
| CLI | `src/signverse/presentation/cli/perception.py` |
| Docs | `docs/perception/**`, `docs/phases/phase-4.md` |
| Tests | `tests/unit/test_perception.py` |

## 4. Files modified

Version 0.5.0 surfaces, README/ROADMAP/ARCHITECTURE/index/CHANGELOG, CLI main mount.

---

## 5. Tests executed

```text
pytest                              # 66 passed
ruff check src tests apps           # clean
mypy src/signverse/perception       # Success
python -m signverse perception info
python -m signverse version         # 0.5.0
```

---

## 6. Validation results

- Synthetic extraction validates (hands present).
- Missing-hands cases emit warnings.
- Export JSON/CSV green; parquet stub.

---

## 7. Known limitations

- Real MediaPipe requires `signverse[perception]` and RGB buffers.
- Structure-only video backends need synthetic or supplied pixel arrays.
- Face mesh refine / GPU device flags are configuration surface; runtime GPU depends on MP build.

---

## 8. Acceptance criteria

| Criterion | Met |
|-----------|-----|
| Canonical landmark models | yes |
| MediaPipe isolated | yes |
| Extractors streaming/batch | yes |
| Registry + config YAML | yes |
| Validator + cache + export | yes |
| CLI commands | yes |
| No feature engineering / sequences / ML | yes |

---

## 9. Exit criteria

Downstream consumers receive only canonical landmark models via `LandmarkExtractor` / `PerceptionRegistry`.

---

## 10. Next phase recommendation

Sequence generation / feature assembly only when explicitly authorized (Phase 5+). Do not start RNN/Bi-LSTM.
