# Supported Datasets

Datasets are **stored independently** under `data/raw/<id>/`. Never mix corpora.

## Primary

| Id | Name | Config |
|----|------|--------|
| `wlasl` | WLASL (Word-Level ASL) | `configs/datasets/wlasl.yaml` |
| `phoenix` | RWTH-PHOENIX-Weather-2014T | `configs/datasets/phoenix.yaml` |
| `include` | INCLUDE (Indian Sign Language) | `configs/datasets/include.yaml` |

## Optional

| Id | Name | Config |
|----|------|--------|
| `lsat` | LSA-T | `configs/datasets/lsat.yaml` |
| `autsl` | AUTSL | `configs/datasets/autsl.yaml` |

## Notes

- Official download URLs and citations are recorded in YAML configs and exposed via `datasets info`.  
- **Video / class counts are not fabricated** in manifests. Fields remain `null` until a real inventory is performed in a later phase.  
- All use is subject to each corpus **license**; SignVerse does not redistribute third-party media in git.
