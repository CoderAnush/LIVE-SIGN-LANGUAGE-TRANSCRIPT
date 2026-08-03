# Annotation Export

`AnnotationExporter` serializes **canonical** bundles only.

## Formats

| Format | Support | Notes |
|--------|---------|-------|
| `json` | Full | Canonical nested structure (`model_dump`) |
| `csv` | Full | Flattened one-row-per-video view |
| `parquet` | Stub interface | Raises `AnnotationExportError` — reserved API, no tensors, no hard pyarrow dep in Phase 2 |

## Non-goals

- Feature tensors  
- Landmark caches  
- Training dataset serialization beyond annotations  
- On-the-fly preprocessing  

```python
from signverse.annotations import AnnotationExporter, ExportFormat

exporter = AnnotationExporter()
exporter.export(bundle, "out.json", fmt=ExportFormat.JSON)
exporter.export(bundle, "out.csv", fmt=ExportFormat.CSV)
```
