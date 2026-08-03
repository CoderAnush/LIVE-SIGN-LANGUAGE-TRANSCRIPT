# Phase 2 — Annotation & Dataset Abstraction Layer

**Status:** Complete  
**Phase ID:** 2  
**Package version:** 0.3.0  
**Dates:** 2026-08-03  
**Authority:** Implementation brief (Annotation & Dataset Abstraction Layer) under governance chain; `idea.md` remains SSoT for architecture freezes  
**Related:** [docs/annotations/](../annotations/README.md) · [ROADMAP](../ROADMAP.md) · [CHANGELOG](../../CHANGELOG.md)

---

## 1. Objectives

Create a unified annotation layer so every supported dataset is expressed through one internal model surface.

- Canonical Pydantic models with provenance / schema versioning  
- Dataset-specific adapters (WLASL, PHOENIX, INCLUDE, AUTSL, LSA-T)  
- Parsing infrastructure for JSON / CSV / TXT / XML  
- Registry, validator, exporter  
- CLI: `signverse annotations …`  
- Documentation and tests  

**Out of scope:** MediaPipe, OpenCV preprocessing, landmarks, features, sequences, RNN/LSTM/Attention/CTC, inference, training, frontend, backend APIs, fabricated production corpora.

**Roadmap note:** `idea.md` / earlier roadmap tables list Phase 2 as media ingestion in some drafts. This delivery follows the authorized Phase 2 brief as **Annotation & Dataset Abstraction Layer**. Media ingestion remains a subsequent phase.

---

## 2. Architecture

```text
Native annotations  →  AnnotationParser
                    →  *Adapter (per dataset)
                    →  AnnotationBundle (canonical)
                    →  AnnotationValidator | AnnotationExporter
AnnotationRegistry  →  plugin adapters + Phase 1 raw path resolution
CLI annotations.*   →  list / info / validate / convert / export
```

Package: `signverse.annotations`  
Schema: `ANNOTATION_SCHEMA_VERSION = "1.0.0"`

---

## 3. Files created

| Area | Paths |
|------|--------|
| Package | `src/signverse/annotations/**` |
| Adapters | `adapters/{base,wlasl,phoenix,include,autsl,lsat}.py` |
| CLI | `src/signverse/presentation/cli/annotations.py` |
| Docs | `docs/annotations/**`, `docs/phases/phase-2.md` |
| Tests | `tests/unit/test_annotations.py` |

## 4. Files modified

| Path | Change |
|------|--------|
| `src/signverse/presentation/cli/main.py` | Mount `annotations` Typer app |
| `src/signverse/__init__.py` | version 0.3.0 |
| `pyproject.toml` | version 0.3.0 |
| `configs/default.yaml` | app version 0.3.0 |
| `src/signverse/application/config.py` | default version 0.3.0 |
| `tests/unit/test_import.py`, `test_cli.py` | version expectations |
| `README.md`, `docs/ROADMAP.md`, `docs/index.md`, `docs/ARCHITECTURE.md` | Phase 2 links |
| `CHANGELOG.md` | 0.3.0 notes |

---

## 5. Tests

```text
pytest                              # 42 passed
ruff check src tests apps           # clean
mypy src/signverse/annotations      # Success: no issues found in 16 source files
python -m signverse annotations list
```

Coverage: adapters (all 5), registry plugins, parser formats, validator (valid/invalid), exporter JSON/CSV + Parquet stub, CLI.

---

## 6. Validation

- On empty raw trees without annotations: load fails with clear adapter error (expected).  
- Ephemeral fixtures validate end-to-end convert/export.  
- No official payload fabricated into `data/raw/`.  

---

## 7. Known limitations

- Parquet export is interface-only (no pyarrow hard dependency).  
- Adapters implement common native layouts; exotic releases may need path overrides via `--path`.  
- Does not reconcile labels against video files on disk (Phase 1 structural validation remains separate).  

---

## 8. Acceptance criteria

| Criterion | Met |
|-----------|-----|
| Canonical models fully typed | yes |
| Adapters isolate all five datasets | yes |
| Registry plugin extension | yes |
| Validator reports | yes |
| Export JSON/CSV + Parquet stub | yes |
| CLI commands | yes |
| Docs under `docs/annotations/` | yes |
| Quality gates (typed, ruff, tests) | yes |
| No Phase 3+ code | yes |

---

## 9. Exit criteria

Future phases must consume **only** canonical annotation objects; raw dataset formats stay inside adapters.

---

## 10. Next phase recommendation

Continue with media ingestion / early perception scaffolding only as authorized by the next phase brief, still under `idea.md` freeze (no production Transformer encoder). Do not implement landmarks or training until their phase opens.
