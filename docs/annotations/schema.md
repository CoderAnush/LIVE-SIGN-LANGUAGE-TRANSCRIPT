# Canonical Annotation Schema

**Schema version:** `1.0.0` — constant `ANNOTATION_SCHEMA_VERSION`

## Provenance (required)

| Field | Meaning |
|-------|---------|
| `dataset` | Dataset id (e.g. `wlasl`) |
| `version` | Dataset/adapter version string |
| `schema_version` | Canonical schema version |
| `source` | File path or load descriptor |
| `timestamp` | UTC load/creation time |

Attached to every metadata and annotation object.

## Core models

| Model | Role |
|-------|------|
| `VideoAnnotation` | Primary trainable unit |
| `GlossAnnotation` | Ordered / timed gloss token |
| `SentenceAnnotation` | Continuous sentence / translation |
| `FrameAnnotation` | Optional frame-level label |
| `VideoMetadata` | URI, fps, size, language, checksum |
| `SignerMetadata` | Signer identity attributes |
| `SplitMetadata` | Split → video id lists |
| `DatasetMetadata` | Corpus-level summary |
| `AnnotationBundle` | Full load result |

Models use **Pydantic v2** with full typing and field constraints (non-empty gloss, non-negative timestamps where set, etc.).

## Bundle contract

`AnnotationBundle`:

- `dataset: DatasetMetadata`
- `videos: list[VideoAnnotation]`
- `signers: list[SignerMetadata]`

Future phases **must** consume this boundary (or individual models within it) — not native CSVs/JSON trees.
