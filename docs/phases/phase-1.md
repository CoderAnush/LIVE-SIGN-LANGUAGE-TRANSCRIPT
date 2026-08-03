# Phase 1 — Dataset Foundation

**Status:** Complete  
**Phase ID:** 1  
**Package version:** 0.2.0  
**Dates:** 2026-08-03  
**Authority:** Implementation brief (Dataset Foundation) under governance chain; `idea.md` remains SSoT for architecture freezes  
**Related:** [docs/datasets/](../datasets/README.md) · [ROADMAP](../ROADMAP.md) · [CHANGELOG](../../CHANGELOG.md)

---

## 1. Objectives

Build a production dataset management system so later phases consume corpora through a registry without hardcoding layout or origin specifics.

- Independent storage per dataset  
- Manifest + metadata schema  
- Registry / validator / download framework / license manager / discovery  
- CLI surface  
- Documentation and tests  

**Out of scope:** MediaPipe, landmarks, training, RNN/Bi-LSTM/Attention/CTC, inference, frontend, backend inference APIs, preprocessing, fabricated sample rows.

---

## 2. Architecture

```text
configs/datasets/*.yaml  →  DatasetRegistry
data/raw/<id>/           →  DatasetValidator / DatasetDiscovery
data/manifests/*.json    ←  DatasetRegistry.write_manifest
CLI datasets.*           →  application surface
DatasetDownloadManager   →  data/downloads + data/cache (explicit only)
LicenseManager           →  license/citation views from config
```

Package: `signverse.data`  
Paths: `DataPaths` + `paths.data_dir` (config-relative).

Note: Original `idea.md` Phase 1 draft text listed domain-contract hardening; this delivered **Dataset Foundation** as authorized by the Phase 1 implementation brief. Domain contract expansion remains available for a near-term phase if required by product sequencing.

---

## 3. Files created

| Area | Paths |
|------|--------|
| Package | `src/signverse/data/**` |
| CLI | `src/signverse/presentation/cli/datasets.py` |
| Configs | `configs/datasets/{wlasl,phoenix,include,lsat,autsl}.yaml` |
| Data tree | `data/**/README.md` |
| Docs | `docs/datasets/**`, `docs/phases/phase-1.md` |
| Tests | `tests/unit/test_datasets.py` |
| Changelog | `CHANGELOG.md` |

## 4. Files modified

| Path | Change |
|------|--------|
| `src/signverse/presentation/cli/main.py` | Mount `datasets` Typer app |
| `src/signverse/__init__.py` | version 0.2.0 |
| `pyproject.toml` | version 0.2.0 |
| `configs/default.yaml` | app version 0.2.0 |
| `tests/unit/test_import.py`, `test_cli.py` | version expectations |
| `.gitignore` | allow data README tree; ignore payloads |
| `README.md`, `docs/ROADMAP.md`, `docs/index.md`, `docs/ARCHITECTURE.md` | Phase 1 links |

---

## 5. Tests executed

```text
pytest                              # 24 passed
ruff check src tests apps           # clean
mypy src/signverse/data ...         # Success: no issues found in 11 source files
python -m signverse datasets list
python -m signverse datasets status
```

Coverage: unit suite for registry, validator, config parse, manifest, license, discovery, download checksum short-circuit, CLI.

---

## 6. Validation results

On clean checkout:

- Registered datasets: `wlasl`, `phoenix`, `include`, `lsat`, `autsl`  
- Local raw trees are scaffold/README only → validation status **`not_present`** until operators place official releases  
- No automatic downloads performed  

---

## 7. Lessons learned

- Distinguishing scaffold READMEs from real payloads avoids false `invalid` on empty monorepos.  
- Keep inventory counts null until measured — prevents fictional catalog metrics.  

---

## 8. Acceptance criteria

| Criterion | Met |
|-----------|-----|
| Enterprise dataset management layer | yes |
| Future consumers use DatasetRegistry | yes |
| No ML / MediaPipe / preprocessing | yes |
| Per-dataset isolation under `data/raw` | yes |
| Manifest + metadata schema | yes |
| CLI list/validate/info/manifest/status | yes |
| Download framework without auto-download | yes |
| Docs under `docs/datasets/` | yes |
| Tests for registry/validator/config/manifest/schema/CLI | yes |

---

## 9. Exit criteria

| Exit | Met |
|------|-----|
| Phase report filed | yes |
| Version bumped 0.2.0 + CHANGELOG | yes |
| Roadmap Phase 1 complete | yes |
| Stop before Phase 2 | yes |

---

## 10. Known limitations

- Official layout expectations for some optional datasets are deliberately minimal until operators supply vendor-specific trees.  
- Archive checksums are operator-supplied (null by default).  
- Download URLs point at official project pages (may require registration/browser flow rather than a single direct archive).  

---

## 11. Next phase

**Do not start automatically.** Next authorized phase should follow `idea.md` sequencing / product instruction (e.g., media ingestion or domain contracts). Phase 2 historical label in constitution: Media Ingestion Pipeline — only when explicitly authorized.

---

## 12. Review history

| Date | Action |
|------|--------|
| 2026-08-03 | Complete Dataset Foundation implementation |
