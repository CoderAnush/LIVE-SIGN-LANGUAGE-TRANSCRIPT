# Dataset Adapters

Adapters convert **native** annotation files into `AnnotationBundle`.

| Dataset id | Class | Primary native formats | Typical paths under `data/raw/<id>/` |
|------------|-------|------------------------|-------------------------------------|
| `wlasl` | `WlaslAdapter` | JSON gloss → instances | `wlasl_v0.3.json`, `nslt_*.json` |
| `phoenix` | `PhoenixAdapter` | Pipe/CSV corpus | `PHOENIX-2014-T.*.corpus.csv` |
| `include` | `IncludeAdapter` | JSON / CSV labels | `labels.csv`, `annotations.json` |
| `autsl` | `AutslAdapter` | CSV / JSON class lists | `train_labels.csv`, `val_labels.csv` |
| `lsat` | `LsatAdapter` | JSON / CSV / TXT lines | `annotations.json`, `annotations.txt` |

## Responsibilities

- Discover default paths via `default_annotation_paths(raw_root)`
- Parse with shared `AnnotationParser`
- Map fields without leaking native keys as top-level API types
- Preserve extras only under `attributes` when useful

## Out of scope for adapters

- Downloading corpora  
- Validating license files  
- Opening video media  
- Computing landmarks or features  

Missing native files raise `AnnotationAdapterError` (clear candidates listed).
