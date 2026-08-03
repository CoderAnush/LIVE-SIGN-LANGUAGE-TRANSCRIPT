# SignVerse AI — Cursor Skills Entry Point

**Document type:** AI agent operating manual  
**Authority hierarchy:** `idea.md` (highest) → `docs/adr/*` (Accepted ADRs) → `docs/ARCHITECTURE.md` / `docs/ROADMAP.md` → this file → `.cursor/rules/*` → code  
**Governance:** [`docs/governance.md`](../docs/governance.md) · Hub: [`docs/index.md`](../docs/index.md)  
**Product architecture:** **Version 1.0 frozen** (Holistic → features → buffer → Bi-LSTM → Attention → CTC → LM → grammar → transcript → speech). Transformers as production encoder are **not** allowed in v1 without superseding ADR.  
**Audience:** Cursor agents and human engineers implementing SignVerse AI  
**Repository:** SignVerse — Real-Time Continuous Sign Language Transcription Platform using Deep Learning  

---

## 1. Purpose

This file is the **entry point** for every implementation session. Cursor must load this document, then read the relevant rule files, before writing or modifying code.

The knowledge base under `.cursor/` exists so that every future phase remains:

- consistent with the locked architecture  
- scalable and maintainable  
- aligned with product vision  
- free of legacy prototype patterns  

This is permanent engineering documentation, not ephemeral chat context.

---

## 2. Project

**Name:** SignVerse AI  

**Subtitle:** Real-Time Continuous Sign Language Transcription Platform using Deep Learning  

**Identity:** Continuous sign language → natural language transcription product with streaming media, temporal deep learning (Bi-LSTM + Attention + CTC), grammar-aware language modeling, optional speech synthesis, production backend/frontend, MLOps, and deployable infrastructure.

**Not this project:** Isolated A–Z alphabet classifiers, single-script OpenCV demos, or the discarded MobileNet prototype.

**Canonical specification:** [`idea.md`](../idea.md) (document version 1.0.0+). If any rule here conflicts with `idea.md`, **`idea.md` always wins**.

---

## 3. Mission

Build a production-ready, research-grade, enterprise-scale continuous sign language transcription platform that converts live sign language video into grammatically correct natural language in real time, with observable latency, privacy defaults, versioned models, and professional software engineering standards.

---

## 4. Architecture summary

```text
Webcam/Client
  → FastAPI REST + WebSocket
  → Media ingestion (OpenCV)
  → MediaPipe Holistic perception
  → Normalized feature sequences
  → Temporal model (RNN → Bi-LSTM → Attention)
  → CTC decoding
  → Language model / grammar correction
  → Partial/final transcript events (+ optional TTS)
  → React client / storage / metrics / deploy
```

**Style:** Modular monolith + Clean Architecture (domain / ports / application / infrastructure / presentation).  

**ML train:** PyTorch. **Serve:** PyTorch reference + ONNX + optional TensorRT.  

**Data ops:** DVC datasets, MLflow experiments. **State:** PostgreSQL + Redis. **Ship:** Docker, Compose, Kubernetes, NGINX.

Full detail: [`.cursor/rules/02-architecture.md`](rules/02-architecture.md) and `idea.md` §§9–14.

---

## 5. How Cursor should behave

| Behavior | Required action |
|----------|-----------------|
| Start of work | Read `idea.md` sections for the active phase, this file, and relevant rules |
| Scope | Implement only the authorized phase unless the user expands scope |
| Architecture | Obey ports/adapters; no domain imports of FastAPI/torch/MediaPipe |
| Quality | Typed code, tests, lint-clean; no silent placeholders |
| Secrets | Never commit secrets, datasets, or model weights |
| Identity | Continuous recognition path only (DDR-004) |
| Docs | Update phase report, changelog, DDR when architecture moves |
| Conflict | Prefer `idea.md`; if user request conflicts, state the conflict and propose a DDR amendment before implementing the violation |
| Stop | When phase exit criteria are met, stop and report; do not bleed into the next phase unprompted |

---

## 6. Reading order

Before any non-trivial implementation, read in this order:

1. **`idea.md`** — Project Constitution + Version 1.0 freeze + active phase detail + related REQ/DDR IDs  
2. **Relevant Accepted ADRs** under `docs/adr/` (always when perception/models/product identity touched)  
3. **`docs/governance.md`** when changing process or architecture ownership  
4. **`.cursor/SKILLS.md`** (this file) — operating workflow  
5. **`.cursor/rules/00-general.md`** — engineering principles  
6. **`.cursor/rules/01-project-overview.md`** — product context  
7. **`.cursor/rules/02-architecture.md`** — structure and dependency rules  
8. **Domain rules for the task** (pick all that apply):

| Task type | Rules to load |
|-----------|----------------|
| Python package work | `03-python.md` |
| Models / train / eval | `04-deep-learning.md`, `07-model-training.md` |
| Data | `05-datasets.md`, `06-feature-engineering.md` |
| Live inference | `08-inference.md`, `17-performance.md` |
| Backend services | `09-backend.md`, `11-api.md`, `12-database.md` |
| UI | `10-frontend.md` |
| Quality | `13-testing.md`, `14-documentation.md` |
| Git/PR | `15-git.md` |
| Security/privacy | `16-security.md` |
| Deploy/observe | `18-deployment.md`, `19-monitoring.md` |
| Every phase start/end | `20-phase-rules.md`, `21-definition-of-done.md` |
| Architecture change | `22-decision-log.md` |
| Long-term options | `23-future-roadmap.md` |

9. **`docs/phases/phase-N.md`** for the previous completed phase (what exists)  
10. **`docs/phases/`** current phase plan from `idea.md` if no report yet  
11. **`docs/index.md`** when unsure where documentation lives  

---

## 7. Absolute rules

These are non-negotiable:

1. **`idea.md` is supreme.**  
2. **No violating Project Constitution (C-01–C-16).**  
3. **No ML models, dataset downloads, or training before the authorized phase.**  
4. **No hardcoding absolute paths.** Config and env only.  
5. **No untyped public Python/TypeScript APIs.**  
6. **No duplicated logic without a DDR and removal plan.**  
7. **No fake success** — ports may raise `NotImplementedPortError` only when the phase explicitly has no adapter yet.  
8. **No secrets, raw datasets, or weights in git.**  
9. **Default privacy is ephemeral media.**  
10. **Continuous recognition is the product**; letter demos are not architecture.  
11. **PyTorch trains; Bi-LSTM is appointed encoder after Phase 8; CTC appointed after Phase 10.**  
12. **Every phase completes with tests + docs + DoD checklist.**  

---

## 8. Implementation workflow

```mermaid
flowchart TD
  A[User assigns phase or task] --> B[Read idea.md + SKILLS + rules]
  B --> C[Confirm phase scope and exit criteria]
  C --> D[Inspect existing code and prior phase report]
  D --> E[Plan file touches]
  E --> F[Implement with tests]
  F --> G[Lint typecheck pytest]
  G --> H{DoD met?}
  H -->|No| F
  H -->|Yes| I[Update docs changelog phase report]
  I --> J[Update DDR if architecture changed]
  J --> K[Report completion + stop]
```

### Step checklist

1. Identify **phase ID** (`0`–`19`) or bugfix scope.  
2. Quote the phase **success** and **exit** criteria from `idea.md`.  
3. Map work to **module IDs** and **ports**.  
4. Implement **vertical slices**: domain → ports → application → infrastructure → presentation → tests.  
5. Prefer small, reviewable diffs.  
6. Run: `ruff`, `black` (or ruff format policy), `mypy` (when enabled), `pytest`.  
7. Fill **Definition of Done** (`.cursor/rules/21-definition-of-done.md`).  
8. Write **phase completion report** if finishing a phase.  
9. Stop until next user instruction for the next phase.  

---

## 9. How phases work

Phases **0–19** are sequential for production path (see `idea.md` §42 and rule `20-phase-rules.md`).

| Band | Phases | Focus |
|------|--------|--------|
| Foundation | 0–6 | Repo, domain, media, perception, sequences, sessions, API |
| Models | 7–11 | RNN → Bi-LSTM → Attention → CTC → LM |
| Productize | 12–15 | ONNX/TRT, web UI, TTS, DB/auth |
| Ops | 16–19 | MLOps, monitoring, K8s, release hardening |

**Phase 0 is complete.** Do not re-scaffold foundations unless repairing regressions.

Agents must not start Phase *N+1* deliverables during Phase *N* unless:

- the user explicitly authorizes multi-phase work, or  
- a dependency is strictly required and already listed as parallel-safe in `idea.md`.

---

## 10. Definition of completion

A task or phase is complete only when:

1. Behavior matches `idea.md` for in-scope requirements.  
2. Tests pass; coverage floor for the phase is met (see `13-testing.md`).  
3. Types and lint pass for changed packages.  
4. Public APIs have docstrings/OpenAPI descriptions.  
5. No weights/datasets/secrets committed.  
6. Documentation updated (`docs/phases/`, README pointer if needed, CHANGELOG from Phase 1).  
7. DDR updated if decisions changed.  
8. Agent reports remaining risks and explicitly states phase exit status.  

Exhaustive checklist: [`.cursor/rules/21-definition-of-done.md`](rules/21-definition-of-done.md).

---

## 11. How to update documentation

| Change type | Update |
|-------------|--------|
| Feature behavior | Code + tests + relevant `docs/` |
| Phase finished | `docs/phases/phase-N.md` with gates evidence |
| Architecture | `idea.md` + this knowledge base if rules drift + DDR |
| Public API | OpenAPI descriptions + `docs/api/` when present |
| User-facing install | Thin `README.md` only; never replace `idea.md` |
| Release | `CHANGELOG.md` |

**Rule:** Documentation is part of the change set, not a follow-up promise.

---

## 12. How to update the decision log

Architectural decisions use **both**:

| Record | Location |
|--------|----------|
| **DDR** | `idea.md` Design Decision Log (constitution locks) |
| **ADR** | `docs/adr/` (lifecycle, review history — see [`docs/adr/README.md`](../docs/adr/README.md)) |

Process detail: [`.cursor/rules/22-decision-log.md`](rules/22-decision-log.md) and [`docs/governance.md`](../docs/governance.md).

Workflow:

1. Detect architecture impact (stack, ports, model family, privacy, deploy topology).  
2. Draft **ADR** from `docs/adr/ADR-000-template.md` (status Proposed).  
3. Draft **DDR** fields for `idea.md` when constitution-level.  
4. On acceptance: status Accepted, append DDR, patch `idea.md` freeze/narrative if needed.  
5. Mirror agent rules into `.cursor/rules/*` when daily behavior changes.  
6. Reference ADR/DDR IDs in the PR body.  

Never implement a conflicting design “just for now” without ADR/DDR.  
Never break Version 1.0 freeze without superseding ADR **and** `idea.md` amendment.

---

## 13. How to update the roadmap

| Roadmap layer | Location | Who updates |
|---------------|----------|-------------|
| Binding phases 0–19 | `idea.md` §42–detailed phases | Architect via DDR if phase goals change |
| Future research versions | `idea.md` §47 + `23-future-roadmap.md` | Research + product |
| Phase completion status | `docs/phases/phase-N.md` | Implementing agent |
| Product changelog | `CHANGELOG.md` | Implementing agent |

When a phase completes, update only status/evidence docs unless the phase definition itself changed.

When proposing v2+ features (Transformers as production encoder, GNN, federated learning), document them in `23-future-roadmap.md` and require a DDR before they replace appointed v1 tech.

---

## 14. Rule index

| File | Topic |
|------|--------|
| [`rules/00-general.md`](rules/00-general.md) | Philosophy and principles |
| [`rules/01-project-overview.md`](rules/01-project-overview.md) | Product overview |
| [`rules/02-architecture.md`](rules/02-architecture.md) | System architecture |
| [`rules/03-python.md`](rules/03-python.md) | Python standards |
| [`rules/04-deep-learning.md`](rules/04-deep-learning.md) | DL conventions |
| [`rules/05-datasets.md`](rules/05-datasets.md) | Dataset policy |
| [`rules/06-feature-engineering.md`](rules/06-feature-engineering.md) | Features / MediaPipe |
| [`rules/07-model-training.md`](rules/07-model-training.md) | Training pipeline |
| [`rules/08-inference.md`](rules/08-inference.md) | Realtime inference |
| [`rules/09-backend.md`](rules/09-backend.md) | FastAPI backend |
| [`rules/10-frontend.md`](rules/10-frontend.md) | React frontend |
| [`rules/11-api.md`](rules/11-api.md) | REST / WebSocket |
| [`rules/12-database.md`](rules/12-database.md) | PostgreSQL / Redis |
| [`rules/13-testing.md`](rules/13-testing.md) | Testing |
| [`rules/14-documentation.md`](rules/14-documentation.md) | Docs standards |
| [`rules/15-git.md`](rules/15-git.md) | Git workflow |
| [`rules/16-security.md`](rules/16-security.md) | Security |
| [`rules/17-performance.md`](rules/17-performance.md) | Performance |
| [`rules/18-deployment.md`](rules/18-deployment.md) | Deployment |
| [`rules/19-monitoring.md`](rules/19-monitoring.md) | Monitoring |
| [`rules/20-phase-rules.md`](rules/20-phase-rules.md) | Phase execution ritual |
| [`rules/21-definition-of-done.md`](rules/21-definition-of-done.md) | DoD checklist |
| [`rules/22-decision-log.md`](rules/22-decision-log.md) | DDR process |
| [`rules/23-future-roadmap.md`](rules/23-future-roadmap.md) | Post-v1 vision |

---

## 15. Quick commands (dev)

```bash
# Python 3.11+
pip install -e ".[dev,api]"
pytest
ruff check src tests apps
signverse version
signverse health
```

Never invent alternate CLI entrypoints that bypass the package (`src/signverse`).

---

## 16. Closing directive

You are implementing a professional AI product platform. Prefer clarity over cleverness, interfaces over concrete coupling, measurements over claims, and `idea.md` over improvisation.

**Begin every phase from knowledge. End every phase with evidence.**
