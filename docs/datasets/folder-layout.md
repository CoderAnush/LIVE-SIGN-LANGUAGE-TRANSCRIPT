# Data Folder Layout

```text
data/
  raw/
    wlasl/
    phoenix/
    include/
    lsat/
    autsl/
  interim/
    cleaned/
    validated/
  processed/
    landmarks/
    sequences/
    tensors/
  metadata/
  manifests/
  cache/
  downloads/
  external/
```

| Path | Owner phase | Content |
|------|-------------|---------|
| `raw/*` | Operator + Phase 1 management | Official dataset releases |
| `interim/*` | Future | Cleaned/validated intermediates |
| `processed/*` | Future (not Phase 1) | Features / tensors |
| `manifests/` | Phase 1 | `manifest.json` per dataset |
| `metadata/` | Phase 1 schema; later inventory | Catalogs |
| `downloads/` | Phase 1 download manager | Staged archives |
| `cache/` | Phase 1 download manager | Sidecars / ephemeral |
| `external/` | Operator | Out-of-tree pointers |

Paths are resolved through `paths.data_dir` in configuration and `signverse.data.paths.DataPaths` — never hardcoded machine paths.
