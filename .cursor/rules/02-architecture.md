# 02 — Architecture

**Title:** SignVerse System Architecture Rules  
**Purpose:** Define structure, boundaries, data flow, and dependency rules agents must not violate.  
**Authority:** [`idea.md`](../../idea.md) §§9–14, 41; DDR-001–DDR-003.  

---

## 1. Purpose

Encode the complete architecture in agent-operable rules: layers, folders, flows, and hard dependency constraints.

---

## 2. Responsibilities

- Keep implementations aligned with Clean Architecture.  
- Prevent framework leakage into domain.  
- Document where new code must land.  

---

## 3. High-level architecture

```mermaid
flowchart TB
  subgraph presentation [Presentation]
    WEB[apps/web React]
    API[apps/api FastAPI]
    CLI[signverse CLI]
  end

  subgraph application [Application]
    SES[SessionOrchestrator]
    STR[StreamCoordinator]
    ASM[TranscriptAssembler]
  end

  subgraph domain [Domain]
    DSES[Session Transcript]
    DMED[FramePacket]
    DREC[Gloss Hypothesis]
  end

  subgraph ports [Ports]
    PPER[IPerceptionEngine]
    PREC[IContinuousRecognizer]
    PLNG[ILanguageDecoder]
  end

  subgraph infra [Infrastructure]
    MP[MediaPipe Holistic]
    TH[PyTorch or ONNX TRT]
    PG[(PostgreSQL)]
    RD[(Redis)]
  end

  WEB --> API
  CLI --> API
  API --> SES
  API --> STR
  SES --> domain
  STR --> PPER
  STR --> PREC
  PREC --> PLNG
  PPER -.implemented by.-> MP
  PREC -.implemented by.-> TH
  SES --> PG
  STR --> RD
```

Cross-ref: `idea.md` §9.

---

## 4. Component diagram (logical modules)

| Module | Role |
|--------|------|
| media | Frame ingest, validate, queue |
| perception | Landmarks → features |
| sequencing | Windows, padding, lengths |
| recognition | Temporal network forward |
| decoding | CTC collapse / beam |
| language | Gloss → grammatical text |
| transcription | Partial/final policy |
| tts | Optional speech |
| session | Lifecycle + authz boundaries |
| mlops | Train track export registry |

---

## 5. Folder responsibilities

| Path | Responsibility | Forbidden |
|------|----------------|-----------|
| `src/signverse/domain` | Pure models, rules | I/O, torch, web |
| `src/signverse/ports` | Protocols only | Concrete adapters |
| `src/signverse/application` | Use cases | HTTP routing details |
| `src/signverse/infrastructure` | Adapters | Business policy ownership |
| `src/signverse/presentation` | CLI/API wiring | Training loops |
| `src/signverse/ml` | Models, losses, decode, train | FastAPI routes |
| `src/signverse/data` | Dataset access | Serving side effects |
| `src/signverse/mlops` | DVC/MLflow helpers | Domain mutations |
| `apps/api` | Process entry | Heavy logic (thin) |
| `apps/web` | UI | Python |
| `apps/worker` | Jobs entry | UI |
| `configs/` | YAML defaults | Secrets |
| `data/`, `models/`, `artifacts/` | Local untracked assets | Source of truth code |
| `tests/` | Verification | Production forks |
| `infrastructure/` | Deploy/observe | Domain logic |
| `docs/` | Knowledge | Contradicting `idea.md` |

Full tree: `idea.md` §14.

---

## 6. Dependency rules

### 6.1 Import law

```text
presentation → application → ports → domain
infrastructure → ports, domain
ml may be used only from infrastructure or application training entrypoints via ports for online path
```

**Online inference path:** presentation → application → ports ← infrastructure (torch/onnx).  
**Training path:** CLI/worker → `signverse.ml.train` → data + models; still share domain types for vocab/hypotheses.

### 6.2 Package boundaries

1. No circular imports between domain and infrastructure.  
2. `apps/*` may import `signverse.*`; `signverse` must not import `apps`.  
3. UI never imports Python modules.  
4. Feature pure functions live outside MediaPipe wrapper classes when testable.  

### 6.3 Enforcement heuristics for agents

If a change requires `import torch` in `domain/`, **stop** and relocate.  
If a router contains CTC math, **extract** to `ml/decode`.  
If two adapters share code, extract to pure helpers, not copy-paste.

---

## 7. Layer separation details

### Domain

- Dataclasses / enums for Session, FramePacket, GlossToken, RecognitionHypothesis.  
- Invariants (e.g., confidence in [0,1] if present).  

### Ports

- `Protocol` interfaces from Phase 0 onward (`IMediaSource`, `IPerceptionEngine`, `IContinuousRecognizer`, …).  
- Extend ports when new capabilities appear—do not make application depend on adapter classes.

### Application

- Orchestration, policies (endpointing, partial rate limits).  
- Config loading and validation.  

### Infrastructure

- OpenCV capture, MediaPipe, Torch/ONNX, Postgres, Redis, TTS vendors.  

### Presentation

- FastAPI routers, WebSocket handlers, Typer commands, Pydantic HTTP schemas.  

---

## 8. Complete data flow

```mermaid
sequenceDiagram
  participant C as Client
  participant A as API
  participant P as Perception
  participant R as Recognizer
  participant L as Language
  C->>A: WS frame
  A->>P: FramePacket
  P->>R: features window
  R->>L: gloss hypothesis
  L-->>A: partial text
  A-->>C: transcript.partial
```

Detailed stages: `idea.md` §11.

Streaming contracts:

- `transcript.partial` unstable  
- `transcript.final` committed  
- backpressure via bounded queues (`realtime.max_frame_queue`)  

---

## 9. Runtime topology (target)

| Process | Role |
|---------|------|
| api | REST + WS |
| worker | offline + train jobs |
| web | static SPA |
| postgres | system of record |
| redis | hot state / pubsub |
| nginx | TLS + reverse proxy |
| mlflow | experiments (optional external) |

Modular monolith first (DDR-002); extract services only when scale evidence exists.

---

## 10. Rules

1. Honor DDR-001 monorepo.  
2. Honor continuous product path DDR-004.  
3. Feature schema version must travel with model packages.  
4. Control plane vs data plane share `session_id` only.  
5. New folders require an update to `idea.md` §14/§41 if permanent.  

---

## 11. Best practices

- Compose graph in one place per process (`create_app()`, CLI factory).  
- Prefer event schemas version field when evolving WS payloads.  
- Keep “fake recognizer” for API tests implementing the same port.  

---

## 12. Examples

**Adding offline batch transcription**

| Do | Don’t |
|----|-------|
| Add `JobService` in application + worker entry | Paste pipeline into a new root script |
| Reuse perception/recognition ports | Reimplement MediaPipe call chain |

---

## 13. Cross-references

- Stack: `idea.md` §13  
- Backend: `09-backend.md`  
- Inference: `08-inference.md`  
- Phases: `20-phase-rules.md`  
