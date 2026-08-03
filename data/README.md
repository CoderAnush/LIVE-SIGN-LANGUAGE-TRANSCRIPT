# data/

Top-level **local data root** for SignVerse AI.

| Subdirectory | Purpose |
|--------------|---------|
| `raw/` | Original datasets, one folder per corpus, **never mixed** |
| `interim/` | Cleaned / validated intermediate products (later phases) |
| `processed/` | Landmarks, sequences, tensors (later phases — empty in Phase 1) |
| `metadata/` | Exportable dataset metadata catalogs |
| `manifests/` | Per-dataset `manifest.json` records |
| `cache/` | Ephemeral cache for download managers |
| `downloads/` | Staged download archives before extraction |
| `external/` | Read-only references to out-of-tree data (pointers only) |

**Rules**

- Paths are resolved from repository configuration (`paths.data_dir`), never hardcoded absolute user paths.
- Raw dataset contents are **gitignored** except README placeholders and optional empty structure.
- Phase 1 provides management only: **no** MediaPipe, landmarks, training, or preprocessing.

See [docs/datasets/folder-layout.md](../docs/datasets/folder-layout.md).
