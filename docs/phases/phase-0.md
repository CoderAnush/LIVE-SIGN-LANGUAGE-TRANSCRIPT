# Phase 0 — Repository Foundation

**Status:** Complete  
**Phase ID:** 0  
**Package version:** 0.1.0  
**Dates:** 2026-08-03  
**Authority:** [`idea.md`](../../idea.md) Phase 0 section  
**Related:** [ADR index](../adr/README.md) · [Governance](../governance.md) · [Quality](../quality.md)

---

## 1. Objectives

Establish the engineering substrate for SignVerse AI without ML models, datasets, or training:

- Installable `signverse` package (`src/` layout)  
- Clean Architecture layers and port Protocols  
- Configuration and structured logging  
- CLI and API health skeleton  
- Docker / Compose / CI baselines  
- `idea.md` as single source of truth  

---

## 2. Deliverables

| Deliverable | Done | Evidence |
|-------------|------|----------|
| Greenfield monorepo after prototype removal | yes | Legacy MobileNet demo removed |
| Installable package | yes | `pyproject.toml`, `src/signverse` |
| Domain / ports / application / infrastructure / presentation | yes | package tree |
| Config manager + YAML | yes | `configs/`, `application/config.py` |
| Logging factory | yes | `infrastructure/logging.py` |
| CLI `version` / `health` | yes | `presentation/cli/main.py` |
| FastAPI `/health` `/ready` | yes | `apps/api/main.py` |
| Docker + Compose | yes | `Dockerfile`, `docker-compose.yml` |
| CI workflow | yes | `.github/workflows/ci.yml` |
| Unit tests for foundation | yes | `tests/unit/*` |
| Constitution document | yes | `idea.md` |

### Explicitly not delivered (by design)

- ML models / weights  
- Datasets / downloads  
- Training loops  
- Continuous recognition adapters  
- Product Web UI beyond folder placeholder  

---

## 3. Files created (foundation)

Representative inventory (not every file):

| Area | Paths |
|------|--------|
| Spec | `idea.md`, `README.md`, `LICENSE` |
| Package | `src/signverse/**` |
| Apps | `apps/api/**`, `apps/web/README.md`, `apps/worker/README.md` |
| Config | `configs/default.yaml`, `configs/logging.yaml`, `configs/modes/*` |
| Tests | `tests/unit/test_*.py` |
| Deploy | `Dockerfile`, `docker-compose.yml` |
| CI | `.github/workflows/ci.yml` |
| Placeholders | `data/`, `models/`, `artifacts/` (gitkeep) |

Later governance artifacts (ADRs, expanded docs) are documented in the **governance upgrade** validation report and are not Phase 0 engineering code.

---

## 4. Architecture

Phase 0 established a **modular monolith** with Clean Architecture boundaries:

```text
presentation  →  application  →  ports  →  domain
infrastructure implements ports
```

Ports introduced (interfaces only): configuration, clock, session repository, media source, perception, continuous recognizer, language decoder, transcript publisher, model registry, metrics sink.

No concrete MediaPipe/PyTorch adapters yet.

Aligned with Version 1.0 freeze narrative: continuous path identity, future Holistic → Bi-LSTM → Attention → CTC (not implemented in Phase 0).

---

## 5. Decisions

| Decision | Record | Notes |
|----------|--------|-------|
| Greenfield restart; discard prototype | DDR-016 | Completed before Phase 0 scaffold |
| Continuous product identity | DDR-004 / [ADR-001](../adr/ADR-001-project-scope.md) | Codified |
| Clean Architecture + ports | DDR-003 | Scaffolded |
| FastAPI health surface | DDR-009 | Health only |

No Transformer or alternate encoder decisions were in scope.

---

## 6. Tests and quality

Commands used during foundation validation:

```text
pytest                 # foundation suite green (10 tests at completion)
ruff check src tests apps
python -m signverse version
python -m signverse health
```

Coverage progressive floors for later phases documented in [`quality.md`](../quality.md) and `idea.md` §36; Phase 0 gate was import/config/cli/api smoke completeness rather than 90% release bar.

---

## 7. Lessons learned

- Nested legacy `.git` under an old clone must be hoisted carefully when restarting a monorepo root.  
- Default Python on some developer machines may be 3.10; package requires ≥3.11.  
- Pydantic field names must avoid shadowing base attributes (`json_logs` not `json`).  
- Knowledge base (`.cursor/`) and ADRs should exist before Phase 1 to reduce agent drift.  

---

## 8. Acceptance / success criteria

| Criterion | Met | Evidence |
|-----------|-----|----------|
| PHASE-0-001 package installable | yes | editable install path |
| PHASE-0-002 `import signverse` | yes | tests + CLI |
| PHASE-0-003 version CLI | yes | prints `0.1.0` |
| PHASE-0-004 default config loads | yes | `test_config.py` |
| PHASE-0-005 unit tests pass | yes | pytest |
| PHASE-0-006 no models/datasets/training | yes | inventory |
| PHASE-0-007 CI workflow exists | yes | `.github/workflows/ci.yml` |
| PHASE-0-008 `idea.md` present | yes | root |

---

## 9. Exit criteria

| Exit criterion | Met | Evidence |
|----------------|-----|----------|
| Foundation ready for Phase 1 domain contracts | yes | package + ports + tests |
| Phase report filed | yes | this document |
| No unauthorized Phase 1+ ML work | yes | scope held |

---

## 10. Deviations and residual risks

| Item | Severity | Mitigation |
|------|----------|------------|
| Full `pip install -e` may require Python 3.11+ env on each machine | low | Document in README |
| Package version 0.1.0 while constitution doc is 1.0.0 | low | Doc version ≠ package version by design until first product release |

---

## 11. Next phase readiness

- **Ready for Phase 1 (Domain Contracts Hardening):** yes  
- **Preconditions:** developers read `idea.md` Phase 1, [SKILLS](../../.cursor/SKILLS.md), and [governance](../governance.md) before coding  
- **Do not:** download datasets or train models until authorized phases  

---

## 12. Review history

| Date | Action | Notes |
|------|--------|-------|
| 2026-08-03 | Complete | Initial foundation |
| 2026-08-03 | Amended | Expanded to governance report template structure |
