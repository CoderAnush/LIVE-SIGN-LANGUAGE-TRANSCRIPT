# SignVerse AI — Master Engineering Specification

**Document Classification:** Internal Engineering Design Specification  
**Document Status:** Canonical — Binding for All Implementation Decisions  
**Document Version:** 1.0.1  
**Product Architecture Version:** **1.0 (FROZEN)**  
**Project Name:** SignVerse AI  
**Subtitle:** Real-Time Continuous Sign Language Transcription Platform using Deep Learning  
**Effective Date:** 2026-08-03  
**Last Updated:** 2026-08-03  
**Owning Role:** Chief Architect / Principal Engineer  
**Audience:** All engineers, researchers, and automated agents contributing to SignVerse AI  
**Supersedes:** Experimental `LIVE-SIGN-LANGUAGE-TRANSCRIPT` prototype (architecturally void); prior `idea.md` drafts v0.1.x  
**Primary Language Pack (v1 focus):** American Sign Language (ASL) continuous gloss-to-text path  
**Repository Layout:** Git monorepo with installable Python package `signverse` (`src/` layout)  
**Governance hub:** [`docs/index.md`](docs/index.md) · [`docs/governance.md`](docs/governance.md) · [`docs/adr/`](docs/adr/) · [`.cursor/SKILLS.md`](.cursor/SKILLS.md)

---

## Version 1.0 Architecture Freeze (Binding)

**Status:** The Version **1.0** product architecture is **frozen**. Implementation phases 0–19 MUST follow this pipeline unless an **Accepted ADR** supersedes the freeze **and** this constitution is amended (DDR + section update).

### Frozen end-to-end path

```text
MediaPipe Holistic
    ↓
Feature Engineering
    ↓
Temporal Buffer / Sequence Windows
    ↓
Bi-LSTM
    ↓
Attention
    ↓
CTC Decoder
    ↓
Language Model
    ↓
Grammar Correction
    ↓
Transcript (partial / final)
    ↓
Speech Synthesis (optional)
```

### Version 1.0 prohibition — Transformers as production encoder

**Transformer-based encoder replacement is NOT allowed during Version 1.0** for production defaults.

- Research explorations may live under `research/*` or non-default baselines.  
- Production appointment of Transformers / Conformers belongs to **Version 2+** unless approved through a superseding **ADR** (see [`docs/adr/ADR-003-bilstm-roadmap.md`](docs/adr/ADR-003-bilstm-roadmap.md)) and a DDR amendment to this document.  
- Related freeze statements: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), DDR-007.

### Authority chain (operational)

```text
idea.md  →  ADR (docs/adr)  →  Architecture/Roadmap docs  →  Cursor rules  →  Implementation
```

Full process: [`docs/governance.md`](docs/governance.md).

---

## How to use this document

This file is **not** a README. It is the **engineering specification, architecture guide, design document, long-term roadmap, and project constitution** for SignVerse AI.

Every future phase **MUST** begin by reading this document before any architectural or implementation decision.

| Rule | Statement |
|------|-----------|
| Authority | If code, docs, or oral plans conflict with `idea.md`, **`idea.md` wins** |
| Completeness | A new engineer or AI agent MUST be able to build the system from this document alone |
| Traceability | Non-trivial decisions MUST map to a section, requirement ID, phase ID, or Decision ID |
| Change control | Architectural changes update the Design Decision Log in the same change set |

### Requirement identifier convention

| Prefix | Domain |
|--------|--------|
| `REQ-FUNC-*` | Functional requirements |
| `REQ-NFR-*` | Non-functional requirements |
| `REQ-ARCH-*` | Architecture |
| `REQ-MED-*` | Media / streaming |
| `REQ-FEAT-*` | Feature engineering |
| `REQ-DATA-*` | Datasets |
| `REQ-SEQ-*` | Sequence generation |
| `REQ-MODEL-*` | Models / training |
| `REQ-EVAL-*` | Evaluation |
| `REQ-API-*` | REST / WebSocket |
| `REQ-UI-*` | Frontend |
| `REQ-BE-*` | Backend application services |
| `REQ-DB-*` | Database |
| `REQ-AUTH-*` | Authentication / authorization |
| `REQ-DEP-*` | Deployment |
| `REQ-MLOPS-*` | MLOps |
| `REQ-OBS-*` | Monitoring / logging |
| `REQ-SEC-*` | Security |
| `REQ-PRIV-*` | Privacy |
| `REQ-PERF-*` | Performance |
| `REQ-SCALE-*` | Scalability |
| `REQ-TEST-*` | Testing |
| `REQ-DOC-*` | Documentation |
| `REQ-GIT-*` | Git / release process |
| `PHASE-*` | Phase gate identifiers |
| `DDR-*` | Design Decision Records |

---

# PROJECT CONSTITUTION

These rules are **mandatory** for every human and agent contributor.

### C-01 — Highest authority

`idea.md` is the highest authority for product architecture, scope, stack, phases, and quality bar.

### C-02 — No silent violations

No implementation may violate this document. If a better approach appears, amend this document first (DDR entry + text update), then implement.

### C-03 — Phase ritual

Every phase begins by reading `idea.md` and confirming the phase ID, deliverables, success criteria, and exit criteria.

### C-04 — Documentation currency

Every completed phase updates:

1. `docs/phases/phase-N.md` completion report  
2. Relevant sections of this document when architecture evolves  
3. `CHANGELOG.md` (once introduced at Phase 1)

### C-05 — No placeholder implementations in committed product paths

Committed code in application, inference, and training product paths must be real implementations or explicitly phase-gated stubs behind Protocol interfaces with runtime `NotImplementedPortError` only in pre-delivery phases. Silent `pass` bodies that pretend to work are forbidden in public APIs.

### C-06 — No duplicated code

Shared logic lives once (domain helpers, utils packages, shared UI components). Copy-paste forks require an explicit DDR justifying temporary duplication and a removal deadline.

### C-07 — No hardcoded paths

Filesystem locations come from configuration (`configs/`, environment variables, settings objects). Absolute developer-machine paths must never appear in source.

### C-08 — Everything must be typed

Python: type hints on all public functions, methods, and module-level APIs; `mypy` clean for package code by Phase 6.  
TypeScript: strict mode; no implicit `any` in committed product UI code.

### C-09 — Everything must be tested

New public behavior requires automated tests in the same change set. Phase gate requires the coverage floor defined in §36 for code touched by that phase.

### C-10 — Public API documentation

Every public function, class, Protocol, REST route, and WebSocket event is documented (docstring or OpenAPI/schema description).

### C-11 — Design Decision Log discipline

All architectural changes require a new `DDR-*` entry (or amendment of an existing DDR with version history).

### C-12 — Continuous recognition identity

SignVerse AI targets **continuous** sign language sequences over time. Isolated static alphabet classifiers are diagnostic tools only, never the product architecture.

### C-13 — Greenfield posture

The discarded experimental ASL MobileNet demo is architecturally void. Do not port its weights, labels, training scripts, or monolithic `app_cam.py` architecture.

### C-14 — Privacy default

Session media retention default is **ephemeral**. Persistent media storage is explicit opt-in with audit logging.

### C-15 — Interface-first ML

Application services depend on Protocols (`ports/`), never on concrete MediaPipe/PyTorch classes at the orchestration layer.

### C-16 — Agent operating procedure

Automated agents MUST:

1. Read this document at session start  
2. Map work to a phase ID  
3. Implement only within that phase’s scope unless instructed otherwise  
4. Prefer additive, testable changes  
5. Stop at phase exit criteria and report gate status  

---

# 1. Vision

SignVerse AI will be the reference open architecture for **production continuous sign language transcription**: a system that watches a person signing, understands the temporal structure of the language, and emits grammatically fluent natural language text (and optional speech) with measurable latency, reliability, and privacy controls.

The long-term vision is a multi-language-pack platform used in:

- accessibility overlays for video calls and classrooms  
- kiosk and reception scenarios  
- research benchmarking of continuous SLR / SLT systems  
- enterprise deployments with SLAs, auth, and audit  

SignVerse AI is not a letter classifier. It is a **streaming AI product** spanning computer vision, sequence modeling, language technology, backend/frontend engineering, and MLOps.

Visual metaphor of the end state:

```text
Live signer → perception features → temporal continuous model
→ CTC / decoder → grammar-aware language model → transcript + TTS
→ web UI / APIs / observability / deployable runtimes
```

---

# 2. Mission

Build a **production-ready, research-grade, enterprise-scale** continuous sign language transcription platform capable of converting live sign language video into grammatically correct natural language in real time.

The repository must demonstrate industry-level competence across:

| Discipline | Evidence in this repo |
|------------|------------------------|
| AI / CV / DL | MediaPipe Holistic features, Bi-LSTM+Attention+CTC, evaluation harness |
| Backend | FastAPI REST + WebSocket, clean architecture, Postgres, Redis |
| Frontend | React + TypeScript + Tailwind realtime UI |
| MLOps | DVC, MLflow, model registry, reproducible training configs |
| Deployment | Docker, Compose, Kubernetes, NGINX, ONNX/TensorRT path |
| Quality | Pytest, Ruff, Black, mypy, CI, high coverage |
| Documentation | This specification + phase reports + API docs |

The product posture is professional: structured monorepo, contracts, observability, typed interfaces, and phased delivery—not a student notebook dump.

---

# 3. Problem Statement

### 3.1 Societal and product problem

Deaf and hard-of-hearing signers communicate in rich visual-spatial languages. Hearing-majority digital systems are overwhelmingly optimized for spoken or written language. Real-time, accurate, low-latency continuous transcription of signing into ambient text remains hard, fragile, or unavailable in commodity software.

### 3.2 Technical problem

Continuous sign language recognition and translation must solve simultaneously:

1. **Temporal dependence** — meaning emerges over sequences of motion, not single frames  
2. **Coarticulation** — signs blend; boundaries are uncertain  
3. **Multichannel signal** — hands, body pose, facial non-manual markers  
4. **Signer variability** — body shape, speed, handedness, style, clothing, lighting  
5. **Alignment problem** — variable-length videos vs gloss/text sequences (CTC-friendly)  
6. **Language gap** — gloss order is not natural language grammar  
7. **Streaming constraints** — partial hypotheses, backpressure, latency SLOs  
8. **Operational realities** — model versions, rollback, privacy, multi-user sessions  

### 3.3 Failure of common demos

Typical open demos:

- classify isolated letters from a single cropped hand image  
- ignore continuous language structure  
- collapse camera, model, and UI into one script  
- provide no versioning, evaluation, API contracts, or deploy path  

### 3.4 Opportunity

A properly engineered continuous SLT stack—with perception, temporal models, CTC, language postprocessing, streaming APIs, and production ops—is both a research platform and an enterprise product substrate.

---

# 4. Goals

| Priority | Goal | Success signal |
|----------|------|----------------|
| P0 | Continuous (not isolated) transcription path | Streaming session emits partial+final text |
| P0 | Realtime webcam inference end-to-end | Browser or local client → live transcript |
| P0 | Bi-LSTM temporal modeling with Attention + CTC | Model roadmap Phases 7–10 complete |
| P0 | Grammar-aware language / LM stage | Phase 11 reduces ungrammatical gloss dumps |
| P0 | REST + WebSocket product API | Contract tests green |
| P0 | Production deploy path | Compose and K8s manifests deployable |
| P1 | Speech synthesis of finals | TTS optional on final segments |
| P1 | MLOps: DVC + MLflow + registry | Reproducible train → register → serve |
| P1 | Enterprise quality bar | Coverage, typing, lint, CI, security baseline |
| P1 | Research-grade evaluation | Gloss and text metrics + reproducible tables |
| P2 | Multi language pack architecture | Pluggable packs beyond initial ASL focus |
| P2 | TensorRT optimized inference skus | Documented GPU latency gains |
| P3 | Multi-signer / multiparty sessions | Productized concurrency |

### Supporting product goals

- Look and feel of a professional product (structure, DX, docs, ops)  
- Enable independent contributors without tribal knowledge  
- Keep `idea.md` complete enough to onboard a new agent mid-project  

---

# 5. Functional Requirements

| ID | Requirement |
|----|-------------|
| `REQ-FUNC-001` | System SHALL accept live webcam video for continuous transcription sessions |
| `REQ-FUNC-002` | System SHALL extract holistic landmarks/features (pose, hands, face) per frame |
| `REQ-FUNC-003` | System SHALL build temporal feature sequences and run continuous recognition |
| `REQ-FUNC-004` | System SHALL support Bi-LSTM-based temporal encoders as the primary modeling family after Phase 8 |
| `REQ-FUNC-005` | System SHALL support attention over temporal encodings after Phase 9 |
| `REQ-FUNC-006` | System SHALL support CTC decoding for alignment-free continuous recognition after Phase 10 |
| `REQ-FUNC-007` | System SHALL apply grammar correction / language modeling after Phase 11 |
| `REQ-FUNC-008` | System SHALL emit partial and final transcript events over WebSocket |
| `REQ-FUNC-009` | System SHALL expose REST APIs for sessions, models, health, and transcript fetch |
| `REQ-FUNC-010` | System SHALL provide a React web application for live transcription UX |
| `REQ-FUNC-011` | System SHALL optionally synthesize speech for final transcript segments |
| `REQ-FUNC-012` | System SHALL version models and allow selection of active language pack / model revision |
| `REQ-FUNC-013` | System SHALL support offline batch transcription jobs (secondary path) after worker phase |
| `REQ-FUNC-014` | System SHALL persist session metadata and committed transcripts when not in ephemeral-only mode |
| `REQ-FUNC-015` | System SHALL authenticate users for non-public product endpoints after auth phase |
| `REQ-FUNC-016` | Operators SHALL train models through documented CLI/training entrypoints with tracked experiments |
| `REQ-FUNC-017` | Operators SHALL evaluate models with standardized metrics and store reports under artifacts |
| `REQ-FUNC-018` | System SHALL provide readiness/liveness endpoints for orchestration |

---

# 6. Non-functional Requirements

| ID | Category | Requirement |
|----|----------|-------------|
| `REQ-NFR-001` | Latency | Partial transcript P50 ≤ 500 ms from frame capture on reference GPU SKU (defined in §34) |
| `REQ-NFR-002` | Latency | Final segment commit P95 ≤ 1500 ms after end-of-sign idle threshold |
| `REQ-NFR-003` | Throughput | Single GPU node SHALL sustain ≥ 1 concurrent 720p 15–30 FPS session at SLO |
| `REQ-NFR-004` | Reliability | API process must not crash on single-session failures; emit structured errors |
| `REQ-NFR-005` | Availability | Compose/K8s deploy targets 99% monthly for non-HA MVP; HA design documented for later |
| `REQ-NFR-006` | Scalability | Horizontal scale-out of API and inference workers via stateless session tokens + Redis |
| `REQ-NFR-007` | Security | No secrets in git; TLS at edge; auth on protected routes |
| `REQ-NFR-008` | Privacy | Default media ephemeral; retention audited |
| `REQ-NFR-009` | Maintainability | Clean architecture boundaries; Ruff/Black/mypy gates |
| `REQ-NFR-010` | Testability | Coverage floors per §36; contract tests for APIs |
| `REQ-NFR-011` | Observability | Structured logs, metrics, traces for session lifecycle and inference latency |
| `REQ-NFR-012` | Reproducibility | Seeds, config hashes, dataset versions, and model hashes recorded |
| `REQ-NFR-013` | Portability | Dockerized services; CPU inference path available (degraded SLO) |
| `REQ-NFR-014` | UX | UI usable on desktop Chrome/Edge; responsive layout; accessible contrast |

---

# 7. Scope

In scope for the full multi-phase program:

1. Continuous sign language recognition and transcription product path  
2. Holistic landmark/feature engineering pipeline  
3. Sequence dataset tooling and versioning (DVC)  
4. Model roadmap: Baseline RNN → Bi-LSTM → Attention → CTC → Language Model  
5. Grammar correction and optional TTS  
6. FastAPI REST + WebSocket backend  
7. React + TypeScript + Tailwind frontend  
8. PostgreSQL session/user metadata; Redis realtime/state  
9. Docker, Docker Compose, Kubernetes, NGINX  
10. ONNX export and TensorRT-oriented inference path  
11. MLflow experiment tracking and model registry integration  
12. GitHub Actions CI/CD baseline  
13. Pytest suite, Ruff, Black, mypy  
14. Enterprise documentation and phase reports  
15. Monitoring, logging, security, and privacy baselines  

Language focus for v1 delivery: **ASL continuous path** with architecture designed for future language packs.

---

# 8. Out of Scope

Explicitly out of scope for the current program (unless a future major version DDR elevates them):

1. Replacing certified human interpreters in regulated medical/legal settings without human oversight  
2. Training foundation video models from scratch as the default path  
3. Supporting every sign language worldwide in v1  
4. AR/VR headset-native clients (architecture may later allow; not committed)  
5. End-to-end encrypted multiparty video conferencing product  
6. Hardware manufacture (gloves, EMG sensors) as required inputs  
7. Guaranteeing human-parity accuracy across all domains  
8. Mobile native iOS/Android apps in v1 (responsive web first)  
9. Non-PyTorch primary training stack  
10. Reviving the discarded MobileNet A–Z classifier product architecture  

---

# 9. High-Level Architecture

```mermaid
flowchart LR
  subgraph clients [Clients]
    WEB[React Web App]
    CLI[signverse CLI]
  end

  subgraph edge [Edge]
    NGX[NGINX]
  end

  subgraph app [Application Plane]
    API[FastAPI REST + WS]
    WRK[Worker Jobs]
  end

  subgraph intel [Intelligence Plane]
    PER[Perception MediaPipe Holistic]
    SEQ[Sequence Windows]
    MOD[Temporal Model Bi-LSTM + Attn]
    CTC[CTC Decoder]
    LM[Grammar / LM]
    TTS[Speech Synthesis]
  end

  subgraph data [Data Plane]
    PG[(PostgreSQL)]
    RD[(Redis)]
    ART[Artifacts / Models Object Store]
    MLF[MLflow]
    DVC[DVC Datasets]
  end

  WEB --> NGX --> API
  CLI --> API
  API --> PER --> SEQ --> MOD --> CTC --> LM
  LM --> API
  LM --> TTS
  API --> PG
  API --> RD
  MOD --> ART
  WRK --> DVC
  WRK --> MLF
```

### Architectural style

- **Modular monolith first** for the Python platform (`signverse` package + `apps/api`)  
- **Clear bounded contexts** for later service extraction (ingestion, inference, transcription)  
- **Contract-first** events and REST schemas  
- **Ports and adapters** for ML and I/O  

---

# 10. Detailed Architecture

### 10.1 Clean Architecture layers

```text
presentation/     CLI, FastAPI routes, WebSocket handlers, schemas
application/      use cases: session orchestrator, stream coordinator, train/eval jobs
domain/           pure models: Session, FramePacket, GlossToken, Hypothesis
ports/            Protocols only
infrastructure/   MediaPipe, PyTorch runtime, Postgres, Redis, filesystem, TTS adapters
```

Dependency rule: **inward only**. Domain has zero framework imports.

### 10.2 Runtime processes (target production topology)

| Process | Role |
|---------|------|
| `api` | REST + WebSocket, orchestrates session lifecycle |
| `worker` | Batch jobs, offline transcription, training launches |
| `postgres` | Durable product metadata |
| `redis` | Pub/sub, short-lived session state, rate limits |
| `mlflow` | Experiments (may be externalized) |
| `nginx` | TLS termination, reverse proxy, static web |
| `web` | Static/SSR React assets |

### 10.3 Inference pipeline modules

| Module | Responsibility |
|--------|----------------|
| `media` | Frame acceptance, timestamps, drop policy |
| `perception` | Holistic landmarks → feature vector |
| `sequencing` | Sliding/rolling windows, normalization |
| `recognition` | Temporal network forward pass |
| `decoding` | CTC greedy/beam + collapse |
| `language` | Grammar correction / LM rescoring |
| `transcription` | Partial/final assembly + event publish |
| `tts` | Speech for finals (optional) |

### 10.4 Control vs data planes

- **Control plane:** auth, session create/stop, model selection, admin  
- **Data plane:** video frames / feature frames / hypotheses / transcript events  

`REQ-ARCH-001`: Control and data planes share session identity (`session_id`) but separate rate limits and backpressure policies.

`REQ-ARCH-002`: ML libraries are infrastructure concerns; domain tests run without GPU libraries whenever pure logic is under test.

---

# 11. Complete Data Flow

### 11.1 Live transcription (happy path)

```mermaid
sequenceDiagram
  participant U as User Browser
  participant API as FastAPI
  participant R as Redis
  participant P as Perception
  participant M as Model Runtime
  participant L as Language
  participant DB as Postgres

  U->>API: POST /v1/sessions
  API->>DB: insert session
  API-->>U: session_id
  U->>API: WS /v1/sessions/{id}/stream
  loop frames
    U->>API: binary/json frame chunk
    API->>P: extract features
    P->>M: push feature vector
    M->>L: hypothesis tokens
    L-->>API: partial text
    API-->>U: transcript.partial
  end
  API->>DB: store finals on commit
  API-->>U: transcript.final
  opt TTS enabled
    API-->>U: audio.final
  end
```

### 11.2 Frame → feature → sequence → hypothesis

```text
FramePacket(ts, image_bytes)
  → HolisticLandmarks(pose, left_hand, right_hand, face)
  → FeatureVector(normalized floats, dim=F)
  → FeatureWindow[T, F]
  → Encoder states (Bi-LSTM + Attention)
  → Logits[T', V]
  → CTC decode → GlossToken[]
  → LM/grammar → text
  → TranscriptSegment(kind=partial|final)
```

### 11.3 Training data flow

```text
Raw videos + gloss/text annotations
  → ingest + QC
  → DVC-tracked dataset version
  → feature extraction offline OR on-the-fly
  → sequence samples (X[T,F], y gloss CTC targets)
  → DataLoader
  → train loop (PyTorch + MLflow)
  → checkpoint + metrics
  → register model package
  → export ONNX
  → optional TensorRT engine build
```

### 11.4 Event types (logical)

| Event | Direction | Meaning |
|-------|-----------|---------|
| `session.created` | server→client | New session metadata |
| `session.started` | server→client | Stream accepted |
| `transcript.partial` | server→client | Unstable text |
| `transcript.final` | server→client | Committed text |
| `transcript.correction` | bi-directional | User/system edit |
| `audio.final` | server→client | TTS payload/ref |
| `session.error` | server→client | Recoverable/fatal error |
| `session.closed` | server→client | Cleanup complete |
| `media.frame` | client→server | Frame payload |
| `client.control` | client→server | pause/resume/end |

---

# 12. System Components

| Component ID | Name | Package / Path | Phase introduced |
|--------------|------|----------------|------------------|
| `CMP-CORE` | Core package | `src/signverse` | 0 |
| `CMP-CFG` | Config manager | `application/config.py` | 0 |
| `CMP-LOG` | Logging | `infrastructure/logging.py` | 0 |
| `CMP-CLI` | CLI | `presentation/cli` | 0 |
| `CMP-API` | FastAPI app | `apps/api` | 0/6 |
| `CMP-SES` | Session domain + service | `domain/session`, application | 1/5 |
| `CMP-MED` | Media ingestion | `domain/media`, infrastructure | 2 |
| `CMP-PER` | MediaPipe Holistic adapter | infrastructure/perception | 3 |
| `CMP-SEQ` | Sequence generation | application + domain | 4 |
| `CMP-DATA` | Dataset toolkit | `signverse.data` | 4 |
| `CMP-RNN` | Baseline RNN | `signverse.ml.models` | 7 |
| `CMP-BLSTM` | Bi-LSTM | `signverse.ml.models` | 8 |
| `CMP-ATTN` | Attention | `signverse.ml.models` | 9 |
| `CMP-CTC` | CTC decode | `signverse.ml.decode` | 10 |
| `CMP-LM` | Grammar/LM | `signverse.ml.language` | 11 |
| `CMP-INF` | Inference runtime | infrastructure/inference | 12 |
| `CMP-WEB` | React client | `apps/web` | 13 |
| `CMP-TTS` | Speech synthesis | infrastructure/tts | 14 |
| `CMP-DB` | Postgres adapters | infrastructure/db | 15 |
| `CMP-AUTH` | AuthN/Z | application/auth | 15 |
| `CMP-MLOPS` | MLflow/DVC tooling | `signverse.mlops` | 16 |
| `CMP-OBS` | Metrics/traces | infrastructure/observability | 17 |
| `CMP-DEP` | K8s/NGINX/Compose prod | `infrastructure/` | 18 |
| `CMP-QA` | Hardening suite | `tests/` + docs | 19 |

---

# 13. Technology Stack

| Layer | Technology | Role |
|-------|------------|------|
| Language (backend/ML) | Python ≥ 3.11 | Platform language |
| DL framework | **PyTorch** | Training and reference inference |
| Vision I/O | **OpenCV** | Capture, decode, resize, viz |
| Landmarks | **MediaPipe Holistic** | Pose + hands + face features |
| Numerics | **NumPy** | Arrays, feature ops |
| API | **FastAPI** | REST + WebSocket |
| Frontend | **React + TypeScript + Tailwind** | Realtime UI |
| Primary DB | **PostgreSQL** | Users, sessions, transcripts metadata |
| Cache / bus | **Redis** | Pub/sub, ephemeral session state |
| Containers | **Docker**, **Docker Compose** | Local and base deploys |
| Orchestration | **Kubernetes** | Production scheduling |
| Edge proxy | **NGINX** | TLS, routing, static assets |
| Optimized inference | **ONNX**, **TensorRT** | Portable and GPU-accelerated serving |
| Experiment tracking | **MLflow** | Metrics, artifacts, registry |
| Dataset versioning | **DVC** | Large data lineage |
| CI | **GitHub Actions** | Lint, typecheck, test, build |
| Tests | **Pytest** | Unit/integration/contract |
| Lint/format | **Ruff**, **Black** | Style and lint |
| Types | **mypy** | Static typing (Python) |
| Packaging | `pyproject.toml`, setuptools | Installable package |

`REQ-MODEL-001`: PyTorch is the sole **primary** training framework. Alternate train backends require a DDR.

`REQ-MODEL-002`: Production may serve ONNX/TensorRT graphs **exported from** PyTorch trained checkpoints.

---

# 14. Repository Structure

Canonical tree (grows by phase; Phase 0 subset already exists):

```text
SignVerse/
  idea.md                          # THIS DOCUMENT — SSoT
  README.md                        # thin product pointer only
  LICENSE
  CHANGELOG.md                     # from Phase 1
  CONTRIBUTING.md                  # from Phase 1
  pyproject.toml
  .gitignore
  .dockerignore
  .env.example
  Dockerfile
  docker-compose.yml
  docker-compose.prod.yml          # later
  configs/
    default.yaml
    logging.yaml
    modes/
      development.yaml
      production.yaml
    models/                        # architecture hyperparams
    train/                         # training recipes
    datasets/                      # dataset manifests (no raw data)
  src/signverse/
    __init__.py
    __main__.py
    py.typed
    domain/
    ports/
    application/
    infrastructure/
    presentation/
    ml/                            # models, decode, language (later phases)
    data/                          # dataset access (later)
    mlops/                         # DVC/MLflow helpers (later)
  apps/
    api/                           # FastAPI entry
    web/                           # React + TS + Tailwind
    worker/                        # jobs
  services/                        # optional future extractables
  infrastructure/
    docker/
    k8s/
    nginx/
    monitoring/
  docs/
    phases/
    architecture/
    api/
    research/
  scripts/
  tests/
    unit/
    integration/
    contract/
    e2e/
  artifacts/                       # gitignored outputs
  data/                            # gitignored datasets
  models/                          # gitignored weights
  .github/workflows/
  .dvc/                            # when DVC enabled
```

`REQ-ARCH-003`: Never commit datasets, raw videos, or model weights to git. Use DVC or object storage + manifests.

---

# 15. Coding Standards

| Rule | Standard |
|------|----------|
| Style | Ruff lint + Black format; line length 100 |
| Typing | Public APIs fully annotated; mypy on `src/signverse` |
| Imports | Absolute package imports (`signverse.*`); no circular deps |
| Architecture | No infrastructure imports from domain |
| Errors | Typed domain errors; map to HTTP codes at presentation edge |
| Logging | Structured; no secrets; include `session_id` when available |
| Config | YAML + env overrides; no hardcoding of hosts/paths |
| Tests | Test module mirrors package path under `tests/` |
| Commits | Conventional commits preferred (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`) |
| Docstrings | Google style for Python public APIs |
| TS | Strict TypeScript; ESLint/Prettier aligned; Tailwind utility discipline |
| Naming | Modules `snake_case`; classes `PascalCase`; constants `UPPER_SNAKE` |

`REQ-GIT-001`: CI fails on Ruff errors, Black drift, mypy errors (from the phase where mypy gate is enabled), or failing Pytest.

---

# 16. Feature Engineering Strategy

### 16.1 Sensory channels (MediaPipe Holistic)

| Channel | Content | Use |
|---------|---------|-----|
| Pose | Upper-body landmarks | Signing space, torso motion |
| Left hand | 21 landmarks | Manual articulators |
| Right hand | 21 landmarks | Manual articulators |
| Face | Selected face mesh / face landmarks | Non-manual markers |

### 16.2 Vectorization principles

`REQ-FEAT-001`: Features MUST be **normalized** to a body-centric coordinate frame (e.g., shoulder mid-point origin, shoulder width scale) to reduce camera distance variance.

`REQ-FEAT-002`: Missing landmarks (off-screen hands) use deterministic masks/zeroing with explicit validity flags—not silent NaNs into the network.

`REQ-FEAT-003`: Optional derivatives (Δ, ΔΔ) may be concatenated after Phase 4 experiments if they improve validation CTC loss without violating latency budget.

### 16.3 Feature dimension contract

A versioned feature schema (`feature_schema_version`) is stored with every model card. Training and inference MUST reject silent schema mismatches.

### 16.4 Online vs offline extraction

| Mode | When | Notes |
|------|------|-------|
| Online | Live sessions | MediaPipe per frame + light smoothing |
| Offline | Dataset build | Same code path as online for parity |

`REQ-FEAT-004`: Online and offline extractors share the same pure transform functions; only I/O adapters differ.

### 16.5 Augmentations (training-only)

- temporal warp (speed jitter)  
- Gaussian landmark noise  
- left/right mirroring with label rules where linguistically valid  
- dropout of intermittent frames  

Augmentations never apply in production inference without a research DDR.

---

# 17. Dataset Strategy

### 17.1 Principles

1. Datasets are **versioned** (DVC + manifest)  
2. Licenses are recorded before use  
3. Train/val/test splits are **frozen per dataset version**  
4. Person-independent splits preferred for generalization claims  
5. Synthetic or toy sequences allowed for unit tests only  

### 17.2 Dataset classes

| Class | Purpose |
|-------|---------|
| `toy` | Tiny synthetic sequences for CI |
| `research` | Public continuous SL corpora (as licensed) |
| `internal` | Private collections (never commit binaries) |
| `eval-holdout` | Locked evaluation pack for release gates |

### 17.3 Manifest schema (logical)

```yaml
dataset_id: wl_asl_cont_v1
version: "1.0.0"
license: "..."
language_pack: asl
modality: video+gloss
splits:
  train: ...
  val: ...
  test: ...
feature_schema_version: "1.0.0"
stats:
  num_videos: ...
  vocab_size: ...
checksum: ...
```

`REQ-DATA-001`: Raw data under `data/` is gitignored; only manifests and DVC pointers are committed.

`REQ-DATA-002`: No dataset download occurs in Phase 0–2 foundation phases. Downloads begin only when the active phase authorizes data work.

### 17.4 Annotation units

Primary intermediate unit: **gloss**. Secondary: natural language free-text translations where available for LM and final evaluation.

---

# 18. Data Processing Pipeline

```mermaid
flowchart TD
  A[Raw video store] --> B[Ingest validation]
  B --> C[Transcode normalize FPS]
  C --> D[Holistic feature extract]
  D --> E[Quality filters]
  E --> F[Sequence packager]
  F --> G[DVC dataset version]
  G --> H[Train loaders]
  G --> I[Eval loaders]
```

Stages:

1. **Ingest validation** — format, duration, missing annotations  
2. **Normalize** — target FPS (configurable, default 30 or 25), resolution bounds  
3. **Extract** — Holistic features to memory-mapped or shard files  
4. **Filter** — drop corrupt tracks, impossible landmark variance  
5. **Package** — sample index with paths, gloss targets, lengths  
6. **Publish** — DVC push + manifest  

`REQ-DATA-003`: Processing is idempotent given the same config hash and source checksums.

---

# 19. Sequence Generation

### 19.1 Goals

Convert continuous streams into training/inference windows compatible with CTC.

### 19.2 Training sequences

| Parameter | Meaning |
|-----------|---------|
| `T` | Number of feature frames in sample |
| `F` | Feature dimension |
| `y` | Gloss index sequence (blank allowed in CTC) |
| `input_lengths` | Valid T per batch item |
| `target_lengths` | Gloss length per batch item |

`REQ-SEQ-001`: Collate functions MUST pad features and provide lengths for CTC.

### 19.3 Streaming inference windows

| Strategy | Description |
|----------|-------------|
| Rolling window | Last `W` frames with stride `S` |
| Growing buffer | From last finalization boundary until max buffer |
| Endpointing | Silence / low-motion idle commits finals |

`REQ-SEQ-002`: Endpointing parameters are config-driven (`realtime.*`), never hardcoded magic numbers in model code.

### 19.4 Vocabulary

- Special tokens: CTC blank, optional OOV  
- Versioned `vocab.json` shipped with model package  
- Training refuses vocab mismatches at load time  

---

# 20. Model Roadmap

Canonical modeling progression (locked):

```text
Phase 7   Baseline RNN
    ↓
Phase 8   Bi-LSTM
    ↓
Phase 9   Attention
    ↓
Phase 10  CTC Decoder
    ↓
Phase 11  Language Model / Grammar Correction
```

### 20.1 Phase 7 — Baseline RNN

**Purpose:** Establish train/eval loops and sequence modeling discipline with a simple unidirectional RNN encoder + linear classifier head (frame/gloss alignment experiments).

**Deliverable model card:** `baseline_rnn_v1`

### 20.2 Phase 8 — Bi-LSTM

**Purpose:** Bidirectional LSTM temporal encoder as the primary continuous recognition backbone.

**Locked architecture family:** Bi-LSTM remains the production encoder family unless a later major-version DDR replaces it (Transformers may appear as research baselines only without changing the production appointment until DDR).

`REQ-MODEL-003`: Production continuous recognizer after Phase 8 **SHALL** use Bi-LSTM as the appointed encoder.

### 20.3 Phase 9 — Attention

**Purpose:** Temporal attention (e.g., multi-head or additive attention over Bi-LSTM outputs) to improve long-span dependencies and non-manual integration.

### 20.4 Phase 10 — CTC Decoder

**Purpose:** Connectionist Temporal Classification loss and decoding (greedy + optional beam) for alignment-free continuous recognition.

`REQ-MODEL-004`: CTC is the appointed alignment-free training objective for continuous recognition.

### 20.5 Phase 11 — Language Model

**Purpose:** Map gloss sequences (or lattice) into grammatically corrected natural language; rescoring and truecasing/punctuation.

Components may include:

- gloss language model  
- neural sequence-to-sequence gloss→text  
- deterministic grammar correction rules for high-frequency patterns  

---

# 21. Training Strategy

### 21.1 Principles

- Config-driven experiments (`configs/train/*.yaml`)  
- Deterministic seeds recorded  
- Mixed precision optional on GPU  
- Early stopping on val CTC loss / WER proxies  
- Checkpointing every N epochs + best model  
- MLflow params/metrics/artifacts  

### 21.2 Standard train loop (logical)

```text
for epoch in epochs:
  train_one_epoch()
  val_metrics = evaluate()
  mlflow.log_metrics(...)
  if improved: save_checkpoint("best")
```

### 21.3 Optimization defaults (overridable)

| Item | Default direction |
|------|-------------------|
| Optimizer | AdamW |
| LR schedule | cosine or reduce-on-plateau |
| Loss (Ph 10+) | CTC |
| Grad clip | enabled |
| Batch | limited by GPU memory; gradient accumulation allowed |

### 21.4 Entry points

```text
signverse train --config configs/train/<recipe>.yaml
signverse evaluate --config ... --checkpoint ...
signverse export-onnx --checkpoint ... --out ...
```

`REQ-MODEL-005`: Training code lives under `src/signverse/ml/` and `scripts/` wrappers only; no one-off untracked notebooks as system of record (notebooks optional in `docs/research` for illustration only).

---

# 22. Evaluation Metrics

| Metric | Level | Purpose |
|--------|-------|---------|
| CTC loss | sequence | training objective monitor |
| Gloss WER | gloss | continuous recognition quality |
| Gloss accuracy (token) | gloss | fine-grained error analysis |
| Text WER | natural language | after LM |
| BLEU / chrF | text | translation quality (where refs exist) |
| Latency P50/P95 | system | realtime SLO |
| FPS processing | system | capacity |
| Dropout rate | system | frames dropped under pressure |
| Finalization delay | system | endpointing lag |

`REQ-EVAL-001`: Release candidates publish a metrics JSON under `artifacts/eval/<run_id>/`.

`REQ-EVAL-002`: Comparisons between models must share the same dataset version and feature schema version.

---

# 23. API Architecture

### 23.1 Style

- Versioned REST under `/v1`  
- WebSocket under `/v1/sessions/{id}/stream`  
- OpenAPI generated from FastAPI  
- Pydantic v2 request/response models  

### 23.2 REST surface (target)

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | `/health` | no | Liveness |
| GET | `/ready` | no | Readiness |
| POST | `/v1/sessions` | yes* | Create session |
| GET | `/v1/sessions/{id}` | yes* | Session metadata |
| POST | `/v1/sessions/{id}/stop` | yes* | End session |
| GET | `/v1/sessions/{id}/transcript` | yes* | Committed transcript |
| GET | `/v1/models` | yes* | List model packs |
| POST | `/v1/jobs/transcribe` | yes | Offline job |
| POST | `/v1/auth/token` | no | Issue token (auth phase) |

\*Public demo mode may relax auth behind explicit config `auth.allow_anonymous` for development only.

### 23.3 WebSocket protocol

- Client → server: binary frames or JSON-wrapped base64; control messages  
- Server → client: JSON events from §11.4  
- Heartbeats and max idle timeout config-driven  

`REQ-API-001`: Partial and final transcripts are different event kinds; clients MUST treat partials as unstable.

`REQ-API-002`: Backward-incompatible API changes require a new version prefix (`/v2`) and DDR.

---

# 24. Frontend Architecture

### 24.1 Stack

React + TypeScript + Tailwind in `apps/web`.

### 24.2 App structure (target)

```text
apps/web/
  src/
    app/
    components/
      camera/
      transcript/
      session/
      layout/
    hooks/
    lib/api/
    lib/ws/
    styles/
    types/
```

### 24.3 UX principles

- One primary composition for live mode: camera + live transcript  
- Clear partial vs final typography (e.g., partial muted/italic; final solid)  
- Explicit privacy indicator (ephemeral mode)  
- Start/stop session controls  
- Model/language pack selector (advanced panel)  
- Optional “speak finals” toggle (TTS)  
- Accessible focus order and contrast  

`REQ-UI-001`: UI MUST never block the camera capture loop on rendering transcript text.

`REQ-UI-002`: All API/WS client types are shared or generated from backend contracts where practical.

---

# 25. Backend Architecture

### 25.1 Application services

| Service | Responsibility |
|---------|----------------|
| `SessionOrchestrator` | create/start/stop/close sessions |
| `StreamCoordinator` | frame admission + backpressure |
| `PerceptionService` | landmarks via port |
| `RecognitionService` | model window inference |
| `DecodingService` | CTC collapse / beam |
| `LanguageService` | grammar / LM |
| `TranscriptAssembler` | partial/final policy |
| `TtsService` | speech synthesis |
| `AuthService` | tokens/roles |
| `JobService` | offline transcription |

### 25.2 Concurrency model

- Async FastAPI for I/O  
- CPU-bound perception/inference in worker threads or process pools when needed  
- Per-session queues with max depth (`realtime.max_frame_queue`)  

### 25.3 Failure policy

- Isolate session failures  
- Emit `session.error` with machine-readable codes  
- Never log raw video payloads  

---

# 26. Database Design

### 26.1 PostgreSQL entities (target)

| Table | Purpose |
|-------|---------|
| `users` | identity |
| `api_keys` / `refresh_tokens` | auth artifacts |
| `sessions` | session metadata, privacy mode, model ids |
| `transcript_segments` | finals + corrections |
| `model_registry_meta` | pointers to artifacts (not weights blobs in DB) |
| `jobs` | offline job state |
| `audit_events` | security/privacy sensitive actions |

### 26.2 Logical ER (simplified)

```mermaid
erDiagram
  USER ||--o{ SESSION : owns
  SESSION ||--o{ TRANSCRIPT_SEGMENT : has
  USER ||--o{ JOB : requests
  MODEL_PACK ||--o{ SESSION : selected
```

### 26.3 Redis usage

| Key pattern | Use |
|-------------|-----|
| `session:{id}:state` | hot session state |
| `session:{id}:partial` | last partial |
| `pubsub:session:{id}` | fanout |
| `ratelimit:user:{id}` | throttling |

`REQ-DB-001`: Postgres is system of record; Redis is ephemeral and reconstructible.

---

# 27. Authentication Strategy

### 27.1 Phased auth

| Phase | Mode |
|-------|------|
| Pre-auth phases | Dev anonymous allowed via config |
| Phase 15+ | JWT access tokens + refresh rotation |

### 27.2 Roles

| Role | Capabilities |
|------|--------------|
| `anonymous` | limited demo sessions if enabled |
| `user` | create sessions, read own transcripts |
| `operator` | jobs, model list expanded |
| `admin` | audit, user management |

`REQ-AUTH-001`: Production config MUST disable anonymous auth.

`REQ-AUTH-002`: Passwords (if used) hashed with modern KDF (e.g., Argon2/bcrypt); prefer SSO later via DDR.

---

# 28. Deployment Strategy

### 28.1 Environments

| Env | Tooling |
|-----|---------|
| Local dev | Docker Compose + hot reload |
| Staging | Compose or small K8s namespace |
| Production | Kubernetes + NGINX + secrets manager |

### 28.2 Packaging

- Multi-stage Docker builds  
- Separate images optional: `api`, `worker`, `web`  
- Config via env + mounted YAML  

### 28.3 Kubernetes (target)

Deployments for api/worker/web; Services; Ingress via NGINX; HPA on CPU/GPU metrics; ConfigMaps/Secrets.

### 28.4 Release artifacts

- container tags `signverse-api:<semver>`  
- Helm or raw manifests under `infrastructure/k8s/`  
- SBOM optional later  

`REQ-DEP-001`: `docker compose up --build` brings up a working API at least (web as phases progress).

---

# 29. MLOps Strategy

```mermaid
flowchart LR
  DATA[DVC dataset] --> TRAIN[Train job]
  TRAIN --> MLF[MLflow run]
  MLF --> REG[Model registry]
  REG --> EXP[ONNX export]
  EXP --> TRT[TensorRT build optional]
  REG --> SERV[Serving package]
  SERV --> MON[Production monitors]
  MON --> TRIG[Retrain decision]
```

| Capability | Tool |
|------------|------|
| Dataset versioning | DVC |
| Experiment tracking | MLflow |
| Model registry | MLflow registry or internal meta table + artifact store |
| CI model tests | smoke load + toy forward |
| Promotion | staging → production flags |

`REQ-MLOPS-001`: Every production model has a model card: dataset version, metrics, feature schema, git commit, export digests.

---

# 30. Monitoring

| Signal | Examples |
|--------|----------|
| RED metrics | request rate, errors, duration |
| Inference | forward_ms, decode_ms, queue_depth |
| Session | active_sessions, drop_rate, finalization_delay |
| Resources | GPU util, CPU, memory |
| Business | sessions_started, finals_emitted |

Targets: Prometheus-compatible metrics endpoint; Grafana dashboards in `infrastructure/monitoring/`.

`REQ-OBS-001`: Every inference request path records latency histogram labels: `model_version`, `stage`.

---

# 31. Logging

| Rule | Detail |
|------|--------|
| Format | Structured text or JSON (`logging.json_logs`) |
| Correlation | `request_id`, `session_id` |
| Levels | DEBUG dev; INFO prod default |
| Redaction | no tokens, no raw frames, no PII free text beyond necessity |
| Libraries | stdlib logging first; adapters allowed later |

Log events of note: session lifecycle, model load, decode failures, auth failures, backpressure drops.

---

# 32. Security

| Control | Requirement |
|---------|-------------|
| Secrets | env / secret manager only (`REQ-SEC-001`) |
| Transport | TLS at edge in staging/prod |
| Input limits | max frame size, max FPS, max session duration |
| AuthZ | object-level checks for session ownership |
| Deps | Dependabot or equivalent; pin majors thoughtfully |
| Containers | non-root user where feasible |
| CORS | explicit origins from config |

`REQ-SEC-002`: WebSocket endpoints enforce the same auth as REST session access.

---

# 33. Privacy

| ID | Rule |
|----|------|
| `REQ-PRIV-001` | Default `privacy_mode=ephemeral`; discard frames after feature extract |
| `REQ-PRIV-002` | Retained mode requires explicit user/org policy and audit_events |
| `REQ-PRIV-003` | Transcript storage separable from media storage |
| `REQ-PRIV-004` | Deletion endpoints/jobs for user data after auth phase |
| `REQ-PRIV-005` | UI discloses capture state and privacy mode |

---

# 34. Performance Targets

Reference hardware tiers:

| Tier | Example | Expectations |
|------|---------|--------------|
| Dev CPU | modern laptop | functional, may miss latency SLO |
| Ref GPU | single consumer/data-center GPU | meet NFR latency |
| Edge GPU | TensorRT SKU | improved P95 |

| Metric | Target (Ref GPU) |
|--------|------------------|
| Partial P50 | ≤ 500 ms |
| Partial P95 | ≤ 900 ms |
| Final P95 | ≤ 1500 ms after idle |
| Capture FPS sustained | 15–30 FPS |
| Queue drops under load | measurable; prefer degrade gracefully |

`REQ-PERF-001`: Performance benchmarks are scripts under `scripts/` with published JSON results for release candidates.

---

# 35. Scalability

| Axis | Strategy |
|------|----------|
| Sessions | multiple async sessions per API replica until GPU bound |
| GPU | dedicated inference workers; queue models |
| Horizontal API | stateless JWT + Redis session affinity optional sticky |
| Data | Postgres vertical then read replicas |
| Models | per language pack scaling |

`REQ-SCALE-001`: Inference workers must be horizontally startable without shared memory assumption.

---

# 36. Testing Strategy

### 36.1 Layers

| Layer | Tools | Focus |
|-------|-------|-------|
| Unit | Pytest | domain, features pure transforms, decode |
| Integration | Pytest | API+session, DB, Redis testcontainers or fakes |
| Contract | Pytest/schemathesis optional | OpenAPI conformance |
| E2E | Playwright later | webcam mocked stream |
| ML smoke | tiny synthetic tensors | forward/backward shapes |
| Load | k6/locust later | WS saturation |

### 36.2 Coverage floors

| Phase range | Floor on changed packages |
|-------------|---------------------------|
| 0–2 | 70% lines for non-stub modules |
| 3–6 | 75% |
| 7–12 | 80% for `ml` + decoding |
| 13–19 | 80% overall platform gate for release |

`REQ-TEST-001`: No phase merge with failing CI tests.

`REQ-TEST-002`: GPU tests are optional markers (`@pytest.mark.gpu`) and skipped on CPU CI.

---

# 37. Documentation Standards

| Artifact | Purpose |
|----------|---------|
| `idea.md` | SSoT constitution (this file) |
| `README.md` | Onboarding pointer only |
| `docs/phases/phase-N.md` | Phase completion evidence |
| `docs/api/` | Human API guides |
| `docs/architecture/` | Diagrams export / ADRs mirror |
| `docs/research/` | papers, ablations |
| Model cards | per production model |
| OpenAPI | machine contract |

`REQ-DOC-001`: Phase completion without `docs/phases/phase-N.md` is incomplete.

`REQ-DOC-002`: Public functions carry docstrings; routes carry `summary`/`description`.

---

# 38. Git Workflow

1. Branch from `main`  
2. Implement a single phase or coherent feature  
3. Ensure tests/lint/types  
4. Update docs + DDR if needed  
5. Open PR with phase checklist  
6. Squash or rebase merge per team preference  
7. Tag releases  

`REQ-GIT-002`: Never force-push `main`.  
`REQ-GIT-003`: Never commit secrets, datasets, or weights.

---

# 39. Branching Strategy

| Branch | Purpose |
|--------|---------|
| `main` | Stable product line; protected |
| `phase/<n>-short-name` | Phase delivery branches |
| `feat/<name>` | Cross-cutting features within a phase |
| `fix/<name>` | Bugfixes |
| `hotfix/<name>` | Production emergencies |
| `research/<name>` | Experimental (may be non-production code behind flags) |

Model upgrades that affect serving require `phase/*` or `feat/*` with model card and metrics attached to PR description.

---

# 40. Release Strategy

| Versioning | Semantic Versioning |
|------------|---------------------|
| `0.x` | Pre-production active development |
| `1.0.0` | First production-capable continuous transcription release after Phase 19 gates |

Release steps:

1. Freeze features on release branch if needed  
2. Full CI green  
3. Evaluation report against holdout  
4. Container images tagged  
5. Changelog entry  
6. Git tag `vX.Y.Z`  
7. Deploy staging → soak → prod  

---

# 41. Folder Responsibilities

| Path | Responsibility | Must not contain |
|------|----------------|------------------|
| `src/signverse/domain` | Pure models/rules | I/O, FastAPI, torch (prefer pure) |
| `src/signverse/ports` | Protocols | Implementations |
| `src/signverse/application` | Use cases | Framework routing details |
| `src/signverse/infrastructure` | Adapters | Business policy beyond mapping |
| `src/signverse/presentation` | CLI/API wiring | Training loops |
| `src/signverse/ml` | Models/train/decode | HTTP handlers |
| `apps/api` | Deployable API entry | Heavy business logic (delegate) |
| `apps/web` | UI | Python |
| `apps/worker` | Jobs entry | UI |
| `configs` | Runtime/train configs | Secrets |
| `data` | Local datasets | Tracked binaries |
| `models` | Local weights | Tracked binaries |
| `artifacts` | Outputs/logs | Source of truth code |
| `tests` | Verification | Production business forks |
| `docs` | Human knowledge | Alternate conflicting architecture |
| `infrastructure` | Deploy/monitor | Application domain logic |
| `scripts` | Thin CLIs around package | Hidden core logic |

---

# 42. Phase Roadmap

Twenty phases: **Phase 0 – Phase 19**.

```mermaid
flowchart TD
  P0[0 Foundation]
  P1[1 Domain Contracts]
  P2[2 Media Ingestion]
  P3[3 Perception Holistic]
  P4[4 Sequences Datasets]
  P5[5 Session Orchestration]
  P6[6 REST WebSocket API]
  P7[7 Baseline RNN]
  P8[8 Bi-LSTM]
  P9[9 Attention]
  P10[10 CTC]
  P11[11 Language Model]
  P12[12 Inference ONNX TRT]
  P13[13 React Web App]
  P14[14 Speech Synthesis]
  P15[15 DB Auth]
  P16[16 MLOps]
  P17[17 Monitoring]
  P18[18 K8s Deploy]
  P19[19 Hardening Release]

  P0-->P1-->P2-->P3-->P4-->P5-->P6
  P6-->P7-->P8-->P9-->P10-->P11
  P11-->P12-->P13-->P14-->P15-->P16-->P17-->P18-->P19
```

Parallelization note: research ablations may proceed on `research/*` branches but cannot redefine production architecture without DDR.

---

# 43. Deliverables for Every Phase

Each phase delivers **all** of the following unless explicitly N/A:

1. Code/config changes meeting phase objectives  
2. Tests for new behavior  
3. `docs/phases/phase-N.md` report  
4. Updated package/version metadata if user-facing  
5. Changelog entry (from Phase 1)  
6. DDR entries if architecture shifted  
7. CI still green  

---

# 44. Acceptance Criteria

Global acceptance for the multi-phase program (v1):

1. Live webcam continuous transcription works in `apps/web`  
2. Pipeline uses Holistic features + Bi-LSTM + Attention + CTC + LM path  
3. REST + WebSocket contracts stable at `/v1`  
4. Grammar-corrected text for finals; optional TTS  
5. Models trained/evaluated with tracked MLflow runs and DVC data versions  
6. Deployable via Docker Compose and Kubernetes manifests  
7. Monitoring and structured logging operational  
8. Security/privacy baselines met  
9. Test coverage and quality gates met  
10. Documentation complete relative to this specification  

Phase-level acceptance = phase success criteria in §46 (Phase Roadmap detailed) + local tests green.

---

# 45. Definition of Done

A unit of work is **Done** only when:

1. Behavior matches `idea.md` for the active phase  
2. Types/lint/tests pass in CI configuration  
3. Public APIs documented  
4. No secrets/datasets/weights committed  
5. No unexplained placeholders in product path  
6. Phase report updated if phase-finishing  
7. DDR updated if decision changed  
8. Peer or agent self-review checklist completed  

---

# 46. Research Roadmap

| Track | Questions |
|-------|-----------|
| Features | Do Δ/ΔΔ landmarks beat raw normalized points? |
| Attention | Additive vs multi-head vs location-aware |
| CTC | Greedy vs beam; LM fusion weight |
| Gloss→text | Rules vs seq2seq vs hybrid |
| Non-manuals | How much face channel gain on val WER? |
| Domain shift | Unseen signers, lighting, camera FOV |
| Compression | ONNX/TRT accuracy delta |
| Multilingual packs | Transfer learning across language packs |

Research outputs live under `docs/research/` and may use `research/*` branches. Winning ideas enter production only via DDR + phase implementation.

---

# 47. Future Versions

| Version | Theme |
|---------|-------|
| v1.x | ASL continuous path, production MVP |
| v2.x | Multi language packs, stronger LM, mobile PWA |
| v3.x | Multiparty sessions, enterprise SSO/SAML, federated eval |
| v4.x | On-device packs as first-class SKU; advanced TRT auto-build matrix |

---

# 48. Known Risks

| ID | Risk | Impact | Mitigation |
|----|------|--------|------------|
| R01 | Dataset license/access delays | Blocks training phases | Toy data + synthetic sequences for engineering; early license review |
| R02 | MediaPipe accuracy in poor lighting | Feature noise | Normalization + augmentation + QC filters |
| R03 | Latency overruns on CPU-only | Misses NFR | Document tiers; GPU path primary |
| R04 | CTC instability / blank collapse | Poor gloss quality | Curriculum, scheduled sampling experiments, beam+LM |
| R05 | Scope creep into social video product | Dilution | Out-of-scope enforcement C-02 |
| R06 | Model drift in production | Quality drop | Monitoring + retrain triggers (MLOps) |
| R07 | Privacy incidents from retained media | Trust/legal | Default ephemeral + audit |
| R08 | GPU multi-session contention | Failures under load | Queue + scale workers |
| R09 | Overfitting to few signers | Inflated metrics | Person-independent splits |
| R10 | Agent non-compliance with idea.md | Architecture rot | Phase ritual + CI doc checks |

---

# 49. Assumptions

1. Users grant camera permission in the browser/OS  
2. v1 language scientific focus is ASL continuous signing with gloss annotations available for training sets used  
3. At least one CUDA-capable machine is available for serious training phases (engineering possible on CPU with toy data)  
4. Contributors use Python 3.11+ and Node LTS for web phases  
5. GitHub Actions is available for CI  
6. Object storage (or local disk for dev) is available for artifacts  
7. The monorepo remains the delivery vehicle through v1  
8. English is the primary written language for natural language output in v1  
9. Open-source dependencies remain license-compatible with MIT project licensing  
10. Phase delivery is sequential unless a phase explicitly marks parallel-safe work  

---

# 50. Glossary

| Term | Definition |
|------|------------|
| ASL | American Sign Language |
| Gloss | Intermediate label for a sign, used before free-text rendering |
| Continuous recognition | Recognition over time-varying sequences, not isolated snapshots |
| CTC | Connectionist Temporal Classification |
| Bi-LSTM | Bidirectional Long Short-Term Memory network |
| Attention | Mechanism weighting temporal encoder states |
| Holistic | MediaPipe solution providing pose, hands, and face landmarks |
| Partial transcript | Unstable live hypothesis |
| Final transcript | Committed segment |
| Language pack | Bundle of vocab, models, decoding, and grammar resources for a SL |
| Feature schema | Versioned layout of the per-frame feature vector |
| Endpointing | Deciding when a signed phrase has ended |
| Session | Stateful realtime transcription unit |
| Port | Protocol interface between application and adapters |
| DDR | Design Decision Record entry in this document |
| SSoT | Single Source of Truth (`idea.md`) |
| MLOps | Practices for reproducible train/evaluate/deploy of ML systems |
| ONNX | Open Neural Network Exchange model format |
| TensorRT | NVIDIA inference optimizer/runtime |
| DVC | Data Version Control |
| WER | Word Error Rate |

---

# DESIGN DECISION LOG (DDR)

Each architectural decision includes: Decision ID, Date, Problem, Alternatives, Chosen Solution, Reason, Consequences.

---

### DDR-001 — Monorepo delivery

| Field | Content |
|-------|---------|
| Decision ID | DDR-001 |
| Date | 2026-08-03 |
| Problem | How to version API, ML, web, and infra together |
| Alternatives | Polyrepo services; packages monorepo; multi-repo with submodules |
| Chosen Solution | Single Git monorepo at SignVerse root |
| Reason | Atomic cross-cutting changes; simpler agent workflows; shared contracts |
| Consequences | Larger checkout; requires clear folder ownership (§41) |

### DDR-002 — Modular monolith first

| Field | Content |
|-------|---------|
| Decision ID | DDR-002 |
| Date | 2026-08-03 |
| Problem | Microservices vs monolith for early speed |
| Alternatives | Full microservices day one; pure scripts; modular monolith |
| Chosen Solution | Modular monolith with extractable boundaries |
| Reason | Correctness and velocity before scale topology |
| Consequences | Must keep package boundaries strict to enable later extraction |

### DDR-003 — Clean Architecture + ports

| Field | Content |
|-------|---------|
| Decision ID | DDR-003 |
| Date | 2026-08-03 |
| Problem | Prevent ML frameworks from infecting domain logic |
| Alternatives | Framework-centric MVC; notebook-driven; ports/adapters |
| Chosen Solution | Domain / ports / application / infrastructure / presentation |
| Reason | Testability and swappable MediaPipe/PyTorch/ONNX adapters |
| Consequences | Slightly more file count; forbidden shortcuts must be reviewed |

### DDR-004 — Continuous recognition product identity

| Field | Content |
|-------|---------|
| Decision ID | DDR-004 |
| Date | 2026-08-03 |
| Problem | Isolated alphabet demos dominate open source and confuse architecture |
| Alternatives | Letter classifier product; continuous sequence product; hybrid equal-class |
| Chosen Solution | Continuous sequence transcription is the product path |
| Reason | Matches mission and real communication needs |
| Consequences | Harder modeling and data requirements; no MobileNet A–Z revival |

### DDR-005 — MediaPipe Holistic for perception

| Field | Content |
|-------|---------|
| Decision ID | DDR-005 |
| Date | 2026-08-03 |
| Problem | Choose perception front-end |
| Alternatives | Raw RGB CNN only; OpenPose; RTMPose; MediaPipe Holistic; commercial SDKs |
| Chosen Solution | MediaPipe Holistic as default perception engine |
| Reason | Multi-channel landmarks (pose/hands/face) with practical latency |
| Consequences | Landmark failure modes; must version feature schema carefully |

### DDR-006 — PyTorch primary training

| Field | Content |
|-------|---------|
| Decision ID | DDR-006 |
| Date | 2026-08-03 |
| Problem | Training framework choice |
| Alternatives | TensorFlow/Keras; JAX; PyTorch |
| Chosen Solution | PyTorch |
| Reason | Ecosystem for sequence models, research velocity, ONNX export |
| Consequences | Team must know Torch; TF not supported as primary |

### DDR-007 — Model roadmap RNN → Bi-LSTM → Attention → CTC → LM

| Field | Content |
|-------|---------|
| Decision ID | DDR-007 |
| Date | 2026-08-03 |
| Problem | How to grow model capability without chaos |
| Alternatives | Jump straight to Transformers; end-to-end RGB video transformers only |
| Chosen Solution | Incremental appointed path Phases 7–11 |
| Reason | Debuggability, pedagogy for engineering quality, solid continuous SLR practice |
| Consequences | Transformers not production-appointed without new DDR |

### DDR-008 — CTC for continuous alignment

| Field | Content |
|-------|---------|
| Decision ID | DDR-008 |
| Date | 2026-08-03 |
| Problem | Align variable signing to gloss sequences |
| Alternatives | Strict frame labels; HMM hybrid; encoder-decoder attention only; CTC |
| Chosen Solution | CTC loss + decoding for continuous recognition core |
| Reason | Standard for unsegmented sequence learning; fits streaming |
| Consequences | Blank token management; beam/LM fusion complexity |

### DDR-009 — FastAPI + WebSocket

| Field | Content |
|-------|---------|
| Decision ID | DDR-009 |
| Date | 2026-08-03 |
| Problem | Realtime API surface |
| Alternatives | Flask+sockets; gRPC streaming only; FastAPI |
| Chosen Solution | FastAPI REST + WebSocket |
| Reason | Async Python, OpenAPI, wide adoption |
| Consequences | WS scaling requires careful sticky/backplane design |

### DDR-010 — React + TypeScript + Tailwind UI

| Field | Content |
|-------|---------|
| Decision ID | DDR-010 |
| Date | 2026-08-03 |
| Problem | Client stack |
| Alternatives | Streamlit-only; Vue; Angular; React+TS+Tailwind |
| Chosen Solution | React + TypeScript + Tailwind |
| Reason | Industry default for product UIs; strong typing; rapid styling |
| Consequences | Node toolchain required; Streamlit not product UI |

### DDR-011 — PostgreSQL + Redis

| Field | Content |
|-------|---------|
| Decision ID | DDR-011 |
| Date | 2026-08-03 |
| Problem | State storage |
| Alternatives | SQLite only; MongoDB; Postgres+Redis |
| Chosen Solution | PostgreSQL system of record + Redis ephemeral/realtime |
| Reason | Strong consistency for product data; speed for sessions |
| Consequences | Ops complexity vs pure SQLite |

### DDR-012 — DVC + MLflow

| Field | Content |
|-------|---------|
| Decision ID | DDR-012 |
| Date | 2026-08-03 |
| Problem | Reproducible data and experiments |
| Alternatives | Ad-hoc folders; W&B only; DVC+MLflow |
| Chosen Solution | DVC for data lineage; MLflow for experiments/registry |
| Reason | Open stack, self-hostable, industry-known |
| Consequences | Learning curve; storage backend configuration needed |

### DDR-013 — ONNX + TensorRT serving path

| Field | Content |
|-------|---------|
| Decision ID | DDR-013 |
| Date | 2026-08-03 |
| Problem | Production inference optimization |
| Alternatives | Pure PyTorch serve forever; TorchScript only; ONNX+TRT |
| Chosen Solution | Export ONNX; optional TensorRT engines |
| Reason | Portability + NVIDIA performance path |
| Consequences | Export validation burden; numerical tolerance tests |

### DDR-014 — Ephemeral media default

| Field | Content |
|-------|---------|
| Decision ID | DDR-014 |
| Date | 2026-08-03 |
| Problem | Camera privacy risk |
| Alternatives | Always store video; opt-out storage; ephemeral default |
| Chosen Solution | Ephemeral default with opt-in retain + audit |
| Reason | Privacy-by-design; reduces breach blast radius |
| Consequences | Harder offline debugging unless user opts in |

### DDR-015 — Quality toolchain Ruff/Black/mypy/Pytest

| Field | Content |
|-------|---------|
| Decision ID | DDR-015 |
| Date | 2026-08-03 |
| Problem | Code quality gates |
| Alternatives | Flake8/isort only; no types; Ruff+Black+mypy+Pytest |
| Chosen Solution | Ruff + Black + mypy + Pytest + GitHub Actions |
| Reason | Modern Python standard set |
| Consequences | CI time; initial typing investment |

### DDR-016 — Greenfield; discard prior prototype architecture

| Field | Content |
|-------|---------|
| Decision ID | DDR-016 |
| Date | 2026-08-03 |
| Problem | Legacy experimental ASL MobileNet code conflicts with mission |
| Alternatives | Refactor legacy; wrap legacy; full delete and restart |
| Chosen Solution | Full delete and restart |
| Reason | Avoid architectural contamination |
| Consequences | No reuse of old weights/scripts |

---

# PHASE ROADMAP — DETAILED (0–19)

For every phase: **Objectives**, **Deliverables**, **Files expected**, **Success criteria**, **Exit criteria**.

---

## Phase 0 — Repository Foundation

**Status:** Complete (as of 2026-08-03)

### Objectives

Establish monorepo substrate: packaging, configs, logging, ports, CLI, API health skeleton, CI, and this constitution—**without** models, datasets, or training.

### Deliverables

- Installable `signverse` package  
- Clean architecture skeletons  
- Port Protocols  
- CLI `version` / `health`  
- FastAPI `/health` `/ready`  
- Docker/Compose baseline  
- GitHub Actions CI  
- `idea.md` SSoT  

### Files expected

```text
idea.md, README.md, LICENSE, pyproject.toml, Dockerfile, docker-compose.yml
configs/**, src/signverse/**, apps/api/**, tests/unit/**, .github/workflows/ci.yml
docs/phases/phase-0.md
```

### Success criteria

- `import signverse` works  
- tests import/config/cli/api health green  
- no weights/datasets/training committed  

### Exit criteria

`PHASE-0-*` gates in `docs/phases/phase-0.md` all satisfied; wait for Phase 1 authorization before expanding scope.

---

## Phase 1 — Domain Contracts Hardening

### Objectives

Harden domain models, shared schemas, error taxonomy, CHANGELOG/CONTRIBUTING, versioned event contracts, and typed settings completeness.

### Deliverables

- Expanded domain models for events, language packs, model refs  
- Shared Pydantic schemas package for API reuse  
- Error code catalog  
- CHANGELOG.md + CONTRIBUTING.md  
- Contract unit tests  

### Files expected

```text
src/signverse/domain/** 
src/signverse/application/schemas/** or presentation/schemas/**
docs/phases/phase-1.md
CHANGELOG.md
CONTRIBUTING.md
tests/unit/test_schemas.py
```

### Success criteria

- All session/transcript/event models documented and tested  
- No untyped public domain constructors  

### Exit criteria

Schema tests green; phase report filed; ready for media ingestion without model code.

---

## Phase 2 — Media Ingestion Pipeline

### Objectives

Deterministic frame packet pipeline: capture adapters (webcam file/stream), timestamps, queueing, drop policy, OpenCV-based decoding utilities.

### Deliverables

- `IMediaSource` adapters for webcam and video file  
- Frame validation (size/fps caps)  
- Backpressure metrics hooks (even if sink is logging)  
- Unit tests with synthetic frames  

### Files expected

```text
src/signverse/infrastructure/media/**
src/signverse/application/stream_coordinator.py
configs/default.yaml (realtime section expanded)
tests/unit/test_media.py
docs/phases/phase-2.md
```

### Success criteria

- File video yields monotonic timestamps  
- Queue overflow drops oldest/newest per config policy and logs  
- No MediaPipe/model dependencies required  

### Exit criteria

Media path alone proven; ready for perception integration.

---

## Phase 3 — Perception (MediaPipe Holistic)

### Objectives

Implement Holistic landmark extraction adapter and normalization feature engineering pure functions.

### Deliverables

- MediaPipe Holistic infrastructure adapter  
- Normalization + validity masks  
- Feature schema `v1` JSON  
- Visualization debug script (optional CLI)  
- Tests with mocked landmarks  

### Files expected

```text
src/signverse/infrastructure/perception/**
src/signverse/application/features/**
configs/models/feature_schema_v1.yaml
tests/unit/test_features.py
docs/phases/phase-3.md
```

### Success criteria

- Frame → fixed-dim feature vector stable across runs with same input  
- Missing hand produces valid mask behavior  
- Adapter is behind `IPerceptionEngine`  

### Exit criteria

Feature schema version frozen for subsequent model phases unless DDR revises.

---

## Phase 4 — Sequence Generation & Dataset Toolkit

### Objectives

Windowing, collate/pad utilities, dataset manifests, toy dataset for CI, DVC scaffolding (no huge downloads required).

### Deliverables

- Sequence builders for train and stream  
- Toy dataset generator  
- Manifest loader  
- DVC initialized structure  
- Tests for padding/lengths  

### Files expected

```text
src/signverse/data/**
src/signverse/application/sequencing/**
configs/datasets/toy.yaml
tests/unit/test_sequences.py
docs/phases/phase-4.md
.dvcignore
```

### Success criteria

- Toy sequences train-loop-ready tensors shapes documented  
- Manifest validation errors on missing fields  

### Exit criteria

Data layer ready for Phase 7 training without blocking product session work.

---

## Phase 5 — Session Orchestration

### Objectives

In-memory (then port-ready) session repository, orchestrator transitions, transcript assembler policies for partial/final.

### Deliverables

- `ISessionRepository` in-memory adapter  
- Finalization/endpointing policy module  
- Session unit tests  

### Files expected

```text
src/signverse/infrastructure/sessions/memory.py
src/signverse/application/session_orchestrator.py
src/signverse/application/transcript_assembler.py
tests/unit/test_session_orchestrator.py
docs/phases/phase-5.md
```

### Success criteria

- Full state machine transitions covered  
- Partial overwrite and final commit behavior correct  

### Exit criteria

Application layer can run a fake recognition port end-to-end in tests.

---

## Phase 6 — REST API + WebSocket Streaming

### Objectives

Production-shaped API: sessions CRUD subset, WS streaming loop with fake/no-op recognizer allowed, CORS, OpenAPI complete for implemented routes.

### Deliverables

- Session REST endpoints  
- WebSocket stream endpoint  
- Pydantic API schemas  
- Contract/integration tests  
- mypy gate enabled on package  

### Files expected

```text
apps/api/**
src/signverse/presentation/api/**
tests/integration/test_ws_session.py
docs/api/overview.md
docs/phases/phase-6.md
```

### Success criteria

- Client can open session, send frames, receive at least heartbeat/partial stubs  
- OpenAPI lists routes  
- Auth still optional via config  

### Exit criteria

API surface ready to swap in real models in later phases without route redesign.

---

## Phase 7 — Baseline RNN

### Objectives

First trainable temporal model; training/eval CLI; MLflow optional lightweight logging; toy+real data path if available.

### Deliverables

- `BaselineRNN` module  
- Train/eval loops  
- Config recipe  
- Metrics JSON output  
- Model card template instance  

### Files expected

```text
src/signverse/ml/models/baseline_rnn.py
src/signverse/ml/train/**
configs/train/baseline_rnn.yaml
tests/unit/test_baseline_rnn_shapes.py
docs/phases/phase-7.md
docs/research/model_card_baseline_rnn.md
```

### Success criteria

- Overfit toy batch (loss decreases) on CPU  
- Checkpoint save/load works  
- Forward signature documented  

### Exit criteria

Training substrate proven; no requirement to beat published SOTA yet.

---

## Phase 8 — Bi-LSTM

### Objectives

Replace/extend encoder with Bi-LSTM backbone appointed for production path.

### Deliverables

- `BiLSTMEncoder` model  
- Config + train recipe  
- Comparison table vs baseline on toy/val  
- Updated inference port wiring  

### Files expected

```text
src/signverse/ml/models/bilstm.py
configs/train/bilstm.yaml
docs/phases/phase-8.md
artifacts/eval/** (gitignored content; report summary in docs)
```

### Success criteria

- Bidirectional states shapes correct  
- Val metric ≤ baseline on same data version (or justified exception in report)  
- `REQ-MODEL-003` satisfied  

### Exit criteria

Bi-LSTM is default encoder for subsequent model phases.

---

## Phase 9 — Attention

### Objectives

Add temporal attention over Bi-LSTM outputs.

### Deliverables

- Attention module(s)  
- Integrated `BiLSTMAttentionModel`  
- Ablation notes  

### Files expected

```text
src/signverse/ml/models/attention.py
src/signverse/ml/models/bilstm_attention.py
configs/train/bilstm_attention.yaml
docs/phases/phase-9.md
docs/research/attention_ablation.md
```

### Success criteria

- Attention weights sum to ~1 per timestep configuration  
- Measurable quality or justified retention decision documented  

### Exit criteria

Attention-enabled model is selectable via config for Phase 10 CTC integration.

---

## Phase 10 — CTC Decoder

### Objectives

CTC loss training, greedy decode, optional beam search, vocab blank handling, continuous label path.

### Deliverables

- CTC loss integration  
- Greedy + beam decoders  
- Metrics: gloss WER  
- Tests for collapse/blank  

### Files expected

```text
src/signverse/ml/decode/ctc.py
src/signverse/ml/losses/ctc.py
configs/train/bilstm_attention_ctc.yaml
tests/unit/test_ctc_decode.py
docs/phases/phase-10.md
```

### Success criteria

- Toy continuous sequences train with CTC  
- Decode deterministic for greedy path  
- `REQ-MODEL-004` satisfied  

### Exit criteria

Continuous decode path ready for language postprocessing.

---

## Phase 11 — Language Model / Grammar Correction

### Objectives

Transform gloss streams into grammatically corrected natural language; punctuation/truecase; optional rescoring.

### Deliverables

- `ILanguageDecoder` concrete adapter(s)  
- Grammar correction pipeline  
- Text WER/BLEU evaluation hooks  
- Config for LM enable/disable  

### Files expected

```text
src/signverse/ml/language/**
configs/models/language_pack_asl_v1.yaml
tests/unit/test_language_decode.py
docs/phases/phase-11.md
```

### Success criteria

- Final text more readable than raw gloss join on documented examples  
- Partial path can bypass heavy LM if latency requires (config)  

### Exit criteria

End-to-end string quality path complete for product wiring.

---

## Phase 12 — Inference Runtime (ONNX / TensorRT path)

### Objectives

Package checkpoints for serving; ONNX export; optional TensorRT build scripts; runtime selector.

### Deliverables

- Export CLI  
- ONNX Runtime adapter  
- TensorRT build script (GPU optional)  
- Numerical parity tests (tolerances)  

### Files expected

```text
src/signverse/infrastructure/inference/**
src/signverse/ml/export/**
scripts/export_onnx.py
scripts/build_tensorrt.py
tests/unit/test_onnx_parity.py
docs/phases/phase-12.md
```

### Success criteria

- ONNX forward matches Torch within tolerance on toy inputs  
- Config can choose `torch|onnx|tensorrt` runtime  

### Exit criteria

Serving path independent of full training stack install.

---

## Phase 13 — Frontend Web Application

### Objectives

React+TS+Tailwind live transcription UX: webcam, WS client, partial/final transcript panel, session controls.

### Deliverables

- `apps/web` production structure  
- Live page  
- API/WS clients  
- Basic e2e smoke (mocked)  

### Files expected

```text
apps/web/** 
docs/phases/phase-13.md
docs/ui/overview.md
```

### Success criteria

- User can start session and see updating transcript UI against API  
- Privacy mode visible  
- Responsive desktop layout  

### Exit criteria

Webcam UX product path complete for demo.

---

## Phase 14 — Speech Synthesis

### Objectives

Optional TTS for final segments; provider adapter interface; browser playback.

### Deliverables

- `ITtsEngine` + concrete adapter (local or cloud-configurable)  
- WS/REST audio event or URL  
- UI toggle  

### Files expected

```text
src/signverse/infrastructure/tts/**
src/signverse/ports (ITtsEngine)
apps/web components for audio
tests/unit/test_tts_port.py
docs/phases/phase-14.md
```

### Success criteria

- Final segment can produce audio when enabled  
- Failure of TTS does not fail transcription session  

### Exit criteria

TTS optional feature production-safe.

---

## Phase 15 — Database & Authentication

### Objectives

Postgres persistence, Redis session hot state, JWT auth, ownership checks.

### Deliverables

- Alembic/migrations or equivalent  
- User/session/transcript tables  
- Auth routes and middleware  
- Integration tests  

### Files expected

```text
src/signverse/infrastructure/db/**
src/signverse/application/auth/**
infrastructure/docker compose postgres+redis services
tests/integration/test_auth_sessions.py
docs/phases/phase-15.md
```

### Success criteria

- Sessions survive API restart when retained mode  
- Users cannot read others’ sessions  
- Anonymous disabled in production config sample  

### Exit criteria

Product data plane enterprise-ready baseline.

---

## Phase 16 — MLOps Hardening

### Objectives

DVC workflows documented and automated where possible; MLflow tracking mandatory for train; model registry promotion notes.

### Deliverables

- `signverse.mlops` helpers  
- Train entrypoints always log to MLflow  
- Registry promotion script  
- CI smoke for toy train  

### Files expected

```text
src/signverse/mlops/**
docs/mlops/overview.md
docs/phases/phase-16.md
.github/workflows/ml-smoke.yml
```

### Success criteria

- Re-run train recipe produces new MLflow run with params/metrics  
- Model card fields complete for a sample model  

### Exit criteria

Reproducible train→register path operational.

---

## Phase 17 — Monitoring & Logging Hardening

### Objectives

Metrics endpoint, dashboards, tracing optional, alert rule examples, request/session correlation guarantees.

### Deliverables

- Prometheus metrics  
- Grafana dashboard JSON  
- Logging correlation middleware  
- Runbooks  

### Files expected

```text
src/signverse/infrastructure/observability/**
infrastructure/monitoring/**
docs/ops/runbook.md
docs/phases/phase-17.md
```

### Success criteria

- Latency histograms visible  
- Error rate panel exists  
- Session id present in log lines for request paths  

### Exit criteria

Operators can diagnose failed sessions without debugger attachment.

---

## Phase 18 — Production Deployment (K8s + NGINX)

### Objectives

Production compose + Kubernetes manifests + NGINX reverse proxy TLS samples + deploy docs.

### Deliverables

- K8s Deployments/Services/Ingress  
- NGINX config  
- Prod compose  
- Deployment guide  

### Files expected

```text
infrastructure/k8s/**
infrastructure/nginx/**
docker-compose.prod.yml
docs/deploy/production.md
docs/phases/phase-18.md
```

### Success criteria

- Staging deploy brings up health/ready green  
- Web served behind NGINX  
- Secrets not in images  

### Exit criteria

Platform deployable beyond localhost developer machine.

---

## Phase 19 — Hardening, Coverage Gate, v1 Release Readiness

### Objectives

Close quality gaps, security review pass, performance bench report, full docs pass, tag release candidate.

### Deliverables

- Coverage ≥ floor  
- Security checklist  
- Performance JSON report  
- v1 RC changelog  
- Final architecture compliance audit vs `idea.md`  

### Files expected

```text
docs/phases/phase-19.md
docs/release/v1-rc.md
artifacts/eval/v1_rc/** (local)
CHANGELOG.md (release notes)
```

### Success criteria

- All P0 goals in §4 met or explicitly deferred with DDR  
- CI green on full suite  
- Acceptance criteria §44 checked  

### Exit criteria

`v1.0.0` tag authorization; program moves to maintenance + research tracks.

---

# DOCUMENT MAINTENANCE

| Event | Update required |
|-------|-----------------|
| New architectural choice | New DDR + narrative section patch |
| Phase complete | `docs/phases/phase-N.md` + changelog |
| API break | DDR + §23 + version bump policy |
| Model family change | DDR amending DDR-007/008 | 
| Stack change | §13 + DDR |

**Document versioning:** bump `Document Version` in the header (semver). Major bump for constitution-level changes; minor for phase roadmap expansions; patch for clarifications.

---

# CLOSING STATEMENT

SignVerse AI is a **greenfield**, enterprise-oriented, research-capable platform for **real-time continuous sign language transcription**.

Primary appointed technical path:

**MediaPipe Holistic → sequence features → Bi-LSTM → Attention → CTC → Language Model → REST/WS + React → optional TTS → Postgres/Redis → Docker/K8s → MLflow/DVC → ONNX/TensorRT.**

Phase 0 foundation exists. All subsequent work **must** open with this document, obey the Project Constitution, and exit with tests, docs, and decision hygiene.

**If conflicts occur, `idea.md` always wins.**
