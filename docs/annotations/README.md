# Annotation Layer

**Phase:** 2  
**Package:** `signverse.annotations`  
**Schema version:** `1.0.0` (`ANNOTATION_SCHEMA_VERSION`)  
**Authority:** Implementation brief under [`idea.md`](../../idea.md) governance chain

---

## Purpose

A **dataset-independent** annotation abstraction so future phases consume only canonical models:

- `VideoAnnotation`
- `GlossAnnotation` / `SentenceAnnotation` / `FrameAnnotation`
- `DatasetMetadata` / `SplitMetadata` / `SignerMetadata` / `VideoMetadata`
- `AnnotationBundle`

Native WLASL / PHOENIX / INCLUDE / AUTSL / LSA-T formats **never leave adapters**.

---

## Docs in this folder

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | Layer design |
| [schema.md](schema.md) | Canonical schema & versioning |
| [adapters.md](adapters.md) | Per-dataset adapters |
| [validation.md](validation.md) | Validator rules |
| [export.md](export.md) | Exporter formats |

Phase report: [`docs/phases/phase-2.md`](../phases/phase-2.md)

---

## CLI

```bash
signverse annotations list
signverse annotations info wlasl
signverse annotations validate -d wlasl --path path/to/native.json
signverse annotations convert wlasl --path path/to/native.json -o out/canonical.json
signverse annotations export wlasl --path path/to/native.json -o out/table.csv -f csv
```

---

## Rules

- No MediaPipe, OpenCV preprocessing, landmarks, tensors, or training in this package  
- No fabricated official corpora — tests use ephemeral fixtures only  
- Paths come from Phase 1 `DatasetRegistry` / `DataPaths` when resolving raw roots  
