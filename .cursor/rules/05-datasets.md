# 05 — Datasets

**Title:** SignVerse Dataset Policy  
**Purpose:** Govern dataset storage, licensing, versioning, validation, splits, and metadata.  
**Authority:** [`idea.md`](../../idea.md) §§17–18; REQ-DATA-*.  

---

## 1. Purpose

Make data handling safe, legal, reproducible, and agent-predictable.

---

## 2. Responsibilities

- Define layout under `data/` and what is allowed in git.  
- Specify manifests, DVC, splits, cleaning, and naming.  

---

## 3. Absolute rules

1. **Never commit raw videos, frames, or large binaries.**  
2. **Never download datasets before the phase that authorizes data work** (not in Phase 0–2).  
3. **Record license before use.**  
4. **Version every training set** used for reported metrics.  
5. Prefer **person-independent splits** for generalization claims.  

---

## 4. Folder layout

```text
data/                          # gitignored content
  raw/                         # original downloads
  interim/                     # partial extracts
  processed/                   # features/sequences ready for loaders
  toy/                         # tiny synthetic for CI (may use generators)
configs/datasets/
  toy.yaml
  <dataset_id>.yaml            # manifest pointers (no binaries)
.dvc/                          # when DVC enabled
*.dvc                          # pointers committed
```

`data/.gitkeep` keeps the folder present.

---

## 5. Licensing

| Action | Required |
|--------|----------|
| Add dataset | Document license in manifest + `docs/research/datasets.md` when created |
| Redistribute | Confirm license allows; else private store only |
| Faces of people | Prefer datasets with research consent terms; follow privacy rules |

If licensing is unclear, **do not train production release candidates** on that data.

---

## 6. Data versioning (DVC)

- DVC tracks large files; git tracks `.dvc` + manifests.  
- Dataset ID format: `<source>_<lang>_<kind>_vN` e.g. `public_asl_cont_v1`.  
- Bump version on any irreversible reprocessing that changes samples or labels.  

`REQ-DATA-001`, `REQ-DATA-003` in `idea.md`.

---

## 7. Validation

Before a dataset version is marked ready:

| Check | Rule |
|-------|------|
| Files exist | All manifesto paths resolve |
| Checksums | Match recorded digests when provided |
| Labels | Non-empty gloss/text where required |
| Lengths | duration/features length > 0 |
| Schema | Annotation fields match schema version |

Fail the pipeline on validation errors (fail fast).

---

## 8. Cleaning

Allowed deterministic cleaning steps:

- drop corrupt videos  
- drop clips without annotations  
- clip extreme outliers by config thresholds  
- re-encode to target FPS/resolution **before** feature extract if configured  

Cleaning config is part of dataset version hash inputs.

---

## 9. Splits

| Split | Use |
|-------|-----|
| train | optimization |
| val | model selection / early stop |
| test | final reporting only |
| eval-holdout | release gate (optional separate pack) |

Rules:

- Freeze splits per dataset version.  
- No test peeking during hyperparameter search.  
- Document whether splits are by clip, by signer, or by gloss balance.  

---

## 10. Naming

| Entity | Pattern |
|--------|---------|
| Dataset id | `snake_case` + version |
| Sample id | stable string, no filesystem absolute paths encoded |
| Feature shard | `{split}/{sample_id}.npy` or documented format |
| Manifest | `configs/datasets/{dataset_id}.yaml` |

---

## 11. Metadata (manifest minimum)

```yaml
dataset_id: toy_asl_cont_v0
version: "0.1.0"
license: "internal-synthetic"
language_pack: asl
modality: features+gloss
feature_schema_version: "1.0.0"
splits:
  train: { num_samples: 32 }
  val: { num_samples: 8 }
  test: { num_samples: 8 }
stats:
  vocab_size: 32
checksum: "..."
```

---

## 12. Dataset classes

| Class | Purpose |
|-------|---------|
| toy | CI / unit overfitting |
| research | public continuous corpora |
| internal | private collections |
| eval-holdout | sealed release measurement |

---

## 13. Best practices

- Generate toy data inside code for CI so laptops need no downloads.  
- Keep processed features regenerable from raw + config when storage allows.  
- Store annotation provenance (annotator tool version, date).  

---

## 14. Examples

**Good agent behavior**

> Implements manifest validation and toy sequence generator in Phase 4 without downloading internet corpora.

**Bad agent behavior**

> Downloads 100GB into `data/` and commits sample videos.

---

## 15. Cross-references

- Processing pipeline: `idea.md` §18  
- Features: `06-feature-engineering.md`  
- Training: `07-model-training.md`  
- Privacy: `16-security.md`  
