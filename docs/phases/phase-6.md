# Phase 6 — Feature Engineering Engine

**Status:** Complete  
**Phase ID:** 6  
**Package version:** 0.7.0  
**Dates:** 2026-08-04  
**Authority:** Implementation brief (Feature Engineering Engine); static features only  
**Related:** [docs/features/](../features/README.md)

---

## 1. Objectives

Enterprise feature layer: `SkeletonGeometry` → `FrameFeatures` with extractors, schema, normalization, validation, registry, export, and CLI. Owns **all** static feature computation for later ML phases.

---

## 2. Architecture

```text
SkeletonGeometry
      ↓
 extractors (hand / pose / face / body / orientation
           + symmetry / relative / confidence / visibility)
      ↓
 FeatureEngine → normalize → FeatureVector + FeatureSchema
      ↓
 FeatureValidator → FrameFeatures
      ├── FeatureCache / FeatureRegistry
      └── FeatureExporter (JSON / CSV / NumPy; Parquet stub)

CLI: signverse features {info,compute,validate,export,inspect}
```

---

## 3. Files created

- `src/signverse/features/**` (engine, pipeline, registry, extractors, models, …)
- `configs/features/default.yaml`
- `src/signverse/presentation/cli/features.py`
- `tests/unit/test_features.py`
- `docs/features/*`, `docs/phases/phase-6.md`

## 4. Files modified

Version **0.7.0** surfaces; README, ROADMAP, ARCHITECTURE, docs/index, CHANGELOG, phases index, CLI main.

---

## 5. Tests & quality

```text
pytest                              # 83 passed
ruff check src tests apps           # clean
mypy src/signverse/features         # Success: 30 source files
python -m signverse features inspect
python -m signverse version         # 0.7.0
```

---

## 6. Known limitations

- Normalization is per-frame (`minmax` / `zscore` / `scale` / `length` on the current vector), not training-set fitted transforms.  
- Parquet export is an interface stub (`FeatureExportError`).  
- Field `feature_schema` (not `schema`) avoids Pydantic `BaseModel` name shadowing.  
- No temporal, sequence, or ML model work (deferred by design).

---

## 7. Exit criteria

- Downstream consumers read **`FrameFeatures` / `FeatureVector` only**  
- No MediaPipe or raw landmark access in this package  
- No temporal windows or sequence builders  

## 8. Next phase

Do **not** begin Phase 7 (Baseline RNN) or sequence assembly until explicitly authorized.
