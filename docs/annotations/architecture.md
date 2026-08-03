# Annotation Architecture

## Responsibility split

```text
Native file (JSON/CSV/TXT/XML)
        │
        ▼
 AnnotationParser   (format only — no corpus semantics)
        │
        ▼
 Dataset Adapter    (WLASL / PHOENIX / INCLUDE / AUTSL / LSA-T)
        │
        ▼
 Canonical models   (VideoAnnotation, …)
        │
        ├── AnnotationValidator → report
        └── AnnotationExporter  → JSON / CSV / Parquet stub
```

`AnnotationRegistry` registers adapters (plugin-style), resolves raw roots via Phase 1, and loads bundles.

## Design constraints

1. **Adapters own quirks.** Split naming, pipe vs comma CSV, nested gloss trees stay private.  
2. **Canonical models own vocabulary.** Downstream code imports `signverse.annotations.models` only.  
3. **Versioned provenance.** Every object carries dataset, version, schema version, source, timestamp.  
4. **No media decoding.** Adapters do not open videos or extract frames.

## Package layout

```text
src/signverse/annotations/
  models.py schema.py parser.py utils.py exceptions.py
  registry.py validator.py exporter.py
  adapters/
    base.py wlasl.py phoenix.py include.py autsl.py lsat.py
```

## Extension

Implement `AnnotationAdapter`, then:

```python
registry = AnnotationRegistry()
registry.register(MyAdapter())
```
