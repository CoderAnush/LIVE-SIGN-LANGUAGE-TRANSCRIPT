# Phase 7 — Temporal Sequence Engine

**Status:** Complete  
**Phase ID:** 7  
**Package version:** 0.8.0  
**Dates:** 2026-08-04  
**Authority:** Implementation brief (Temporal Sequence Engine); no ML models  
**Related:** [docs/sequences/](../sequences/README.md)

---

## 1. Objectives

Temporal assembly: ordered `FrameFeatures` → `TemporalSequence` / `SequenceBatch` with windowing, padding, masks, sampling, batching, validation, export. Owns all temporal operations for later RNN/Bi-LSTM phases.

---

## 2. Architecture

```text
signverse.sequences
  builder / padding / masking / batching / sampler
  registry / cache / validator / exporter / pipeline
CLI: signverse sequences …
```

---

## 3. Files created

`src/signverse/sequences/**`, `configs/sequences/default.yaml`, CLI, docs, tests, phase report.

## 4. Files modified

Version 0.8.0 surfaces; README/ROADMAP/ARCHITECTURE/index/CHANGELOG; CLI main.

---

## 5. Tests & quality

```text
pytest                              # 91 passed
ruff check src tests apps           # clean
mypy src/signverse/sequences        # Success: 24 source files
python -m signverse sequences inspect
python -m signverse version         # 0.8.0
```

---

## 6. Known limitations

- Parquet export is an interface stub.  
- Sampling is stream-ordering only (not label-aware dataset balancing beyond video_id).  
- No automatic FPS re-timestamping; timestamps validated when present.

---

## 7. Exit criteria

Downstream models consume **`TemporalSequence`** only — no ad-hoc windowing outside this package.

## 8. Next phase

Do **not** begin Phase 8 (models / Bi-LSTM path) until authorized. No RNN training here.
