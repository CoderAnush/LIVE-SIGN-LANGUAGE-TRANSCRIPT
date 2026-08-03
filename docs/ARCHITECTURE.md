# Architecture Overview

**Project:** SignVerse AI  
**Authority:** [`idea.md`](../idea.md) is supreme. This document is a navigational summary and freeze statement, not a second constitution.  
**Decisions:** [docs/adr/](adr/README.md) · DDRs in `idea.md`

---

## Purpose

Provide a concise architecture entry point for humans and agents, and declare the **Version 1.0 architecture freeze**.

Deep detail remains in:

- [`idea.md`](../idea.md) §§9–14, 20–28  
- [`.cursor/rules/02-architecture.md`](../.cursor/rules/02-architecture.md)  
- ADRs under [`adr/`](adr/)  

---

## Version 1.0 architecture freeze

**Status:** Frozen for Version 1.0 product delivery (phases 0–19 unless an Accepted ADR + `idea.md` amendment supersedes).

### Frozen pipeline

```text
MediaPipe Holistic
    ↓
Skeletal Geometry (SkeletonGeometry)
    ↓
Feature Engineering (FrameFeatures)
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
Transcript (partial / final events)
    ↓
Speech Synthesis (optional)
```

### Explicit Version 1.0 prohibitions

| Change | Version 1.0 |
|--------|-------------|
| Transformer-based **production encoder replacement** | **Not allowed** without superseding ADR + DDR |
| Replacing continuous identity with letter-classifier product | **Not allowed** ([ADR-001](adr/ADR-001-project-scope.md)) |
| Replacing Holistic without ADR | **Not allowed** ([ADR-002](adr/ADR-002-mediapipe-holistic.md)) |
| Alternate primary train framework vs PyTorch | **Not allowed** without DDR/ADR |

Transformer / Conformer exploration → Version 2 or `research/*` non-default baselines ([future roadmap](../.cursor/rules/23-future-roadmap.md), [ADR-003](adr/ADR-003-bilstm-roadmap.md)).

---

## Style

- Modular monolith first  
- Clean Architecture: domain · ports · application · infrastructure · presentation  
- Continuous recognition identity  
- Streaming-first API (REST control plane + WebSocket data plane)  

```mermaid
flowchart LR
  WEB[Web Client] --> API[FastAPI]
  API --> APP[Application Services]
  APP --> PER[Perception Port]
  APP --> REC[Recognition Port]
  APP --> LNG[Language Port]
  PER --> MP[MediaPipe Holistic]
  REC --> M[Bi-LSTM + Attn + CTC]
  LNG --> LM[LM / Grammar]
```

---

## Folder map (implementation)

See `idea.md` §14 / §41. High-signal roots:

| Path | Role |
|------|------|
| `src/signverse/` | Installable platform package |
| `src/signverse/data/` | Dataset registry / validation / download framework (Phase 1) |
| `src/signverse/annotations/` | Canonical annotation models + adapters (Phase 2) |
| `src/signverse/video/` | Video read / validate / stream / cache infrastructure (Phase 3) |
| `src/signverse/perception/` | Landmark perception; MediaPipe isolated (Phase 4) |
| `src/signverse/geometry/` | Skeletal geometry from landmarks (Phase 5) |
| `src/signverse/features/` | Static FrameFeatures engineering (Phase 6) |
| `src/signverse/sequences/` | Temporal sequences from FrameFeatures (Phase 7) |
| `src/signverse/models/` | Baseline RNN training platform (Phase 8) |
| `configs/datasets/` | Per-dataset YAML configs |
| `configs/perception/` | Perception extraction defaults |
| `configs/geometry/` | Geometry engine defaults |
| `configs/features/` | Feature engineering defaults |
| `configs/sequences/` | Sequence windowing defaults |
| `configs/models/` | Baseline RNN / train defaults |
| `apps/api` | API process |
| `apps/web` | React client (later phases) |
| `configs/` | YAML configuration |
| `data/` | Local dataset tree (payloads separate from annotation models) |
| `docs/` | Human + governance docs |
| `.cursor/` | Agent knowledge base |
| `research/` | Research process (non-default) |

---

## Related documents

- [Governance](governance.md) — authority chain  
- [Roadmap](ROADMAP.md) — phases 0–19  
- [API docs](api/README.md)  
- [Quality](quality.md)  
- [Index](index.md)  
- [SKILLS](../.cursor/SKILLS.md)  
