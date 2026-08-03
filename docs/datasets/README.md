# Dataset Documentation

Phase 1 delivers an **enterprise dataset management layer** for SignVerse AI.

| Document | Topic |
|----------|--------|
| [supported-datasets.md](supported-datasets.md) | WLASL, PHOENIX, INCLUDE, LSA-T, AUTSL |
| [folder-layout.md](folder-layout.md) | `data/` tree |
| [metadata.md](metadata.md) | Video metadata schema |
| [manifest.md](manifest.md) | `manifest.json` contract |
| [validation.md](validation.md) | `DatasetValidator` |
| [licenses.md](licenses.md) | LicenseManager & policy |

## Components

| Type | Module |
|------|--------|
| Registry | `signverse.data.registry.DatasetRegistry` |
| Validator | `signverse.data.validator.DatasetValidator` |
| Download | `signverse.data.download.DatasetDownloadManager` |
| License | `signverse.data.license_manager.LicenseManager` |
| Discovery | `signverse.data.discovery.DatasetDiscovery` |

## CLI

```bash
python -m signverse datasets list
python -m signverse datasets info wlasl
python -m signverse datasets validate
python -m signverse datasets validate --dataset wlasl --write-manifest
python -m signverse datasets manifest wlasl
python -m signverse datasets status
python -m signverse datasets download wlasl   # explicit only; not automatic
```

## Non-goals (Phase 1)

- MediaPipe / landmarks  
- Preprocessing  
- Model training  
- Mixed multi-dataset folders  

Authority: [`idea.md`](../../idea.md) · [Phase report](../phases/phase-1.md) · [Governance](../governance.md)
