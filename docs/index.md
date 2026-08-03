# SignVerse Documentation Index

**Navigation hub for SignVerse AI engineering documentation.**  
**Supreme authority:** [`idea.md`](../idea.md) — if anything conflicts, `idea.md` wins.

---

## Start here

| Audience | Read first |
|----------|------------|
| Every engineer / agent | [`idea.md`](../idea.md) → [`.cursor/SKILLS.md`](../.cursor/SKILLS.md) |
| Architecture | [ARCHITECTURE.md](ARCHITECTURE.md) · [adr/](adr/README.md) |
| Process | [governance.md](governance.md) |
| Current plan | [ROADMAP.md](ROADMAP.md) |
| Phase evidence | [phases/](phases/README.md) |

---

## Catalog

### Constitution and product

| Document | Description |
|----------|-------------|
| [`idea.md`](../idea.md) | Master engineering specification (SSoT) |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture summary + **v1.0 freeze** |
| [ROADMAP.md](ROADMAP.md) | 20-phase roadmap index |
| [governance.md](governance.md) | Authority chain, approvals, ownership |
| [quality.md](quality.md) | Measurable engineering quality targets |
| [`README.md`](../README.md) | Thin product onboarding |

### Architecture Decision Records

| Document | Description |
|----------|-------------|
| [adr/README.md](adr/README.md) | ADR purpose, status, lifecycle |
| [adr/ADR-000-template.md](adr/ADR-000-template.md) | New ADR template |
| [adr/ADR-001-project-scope.md](adr/ADR-001-project-scope.md) | Continuous SL product scope |
| [adr/ADR-002-mediapipe-holistic.md](adr/ADR-002-mediapipe-holistic.md) | MediaPipe Holistic |
| [adr/ADR-003-bilstm-roadmap.md](adr/ADR-003-bilstm-roadmap.md) | Bi-LSTM / CTC roadmap freeze |

### API

| Document | Description |
|----------|-------------|
| [api/README.md](api/README.md) | API philosophy and index |
| [api/rest.md](api/rest.md) | REST conventions |
| [api/websocket.md](api/websocket.md) | WebSocket streaming conventions |

### Phases

| Document | Description |
|----------|-------------|
| [phases/README.md](phases/README.md) | Phase report process |
| [phases/template.md](phases/template.md) | Report template |
| [phases/phase-0.md](phases/phase-0.md) | Phase 0 completion evidence |
| [phases/phase-1.md](phases/phase-1.md) | Phase 1 Dataset Foundation evidence |
| [phases/phase-2.md](phases/phase-2.md) | Phase 2 Annotation Layer evidence |
| [phases/phase-3.md](phases/phase-3.md) | Phase 3 Video Infrastructure evidence |
| [phases/phase-4.md](phases/phase-4.md) | Phase 4 Perception Layer evidence |
| [phases/phase-5.md](phases/phase-5.md) | Phase 5 Geometry Engine evidence |
| [phases/phase-6.md](phases/phase-6.md) | Phase 6 Feature Engineering evidence |
| [phases/phase-7.md](phases/phase-7.md) | Phase 7 Temporal Sequence Engine evidence |
| [phases/phase-8.md](phases/phase-8.md) | Phase 8 Baseline RNN evidence |

### Datasets

| Document | Description |
|----------|-------------|
| [datasets/README.md](datasets/README.md) | Dataset management index |
| [datasets/supported-datasets.md](datasets/supported-datasets.md) | Supported corpora |
| [datasets/folder-layout.md](datasets/folder-layout.md) | `data/` layout |
| [datasets/manifest.md](datasets/manifest.md) | Manifest contract |
| [datasets/metadata.md](datasets/metadata.md) | Video metadata schema |
| [datasets/validation.md](datasets/validation.md) | Validator behavior |
| [datasets/licenses.md](datasets/licenses.md) | License manager |

### Annotations

| Document | Description |
|----------|-------------|
| [annotations/README.md](annotations/README.md) | Canonical annotation layer index |
| [annotations/architecture.md](annotations/architecture.md) | Layer design |
| [annotations/schema.md](annotations/schema.md) | Schema & versioning |
| [annotations/adapters.md](annotations/adapters.md) | Dataset adapters |
| [annotations/validation.md](annotations/validation.md) | Validator rules |
| [annotations/export.md](annotations/export.md) | Export formats |

### Video

| Document | Description |
|----------|-------------|
| [video/README.md](video/README.md) | Video infrastructure index |
| [video/architecture.md](video/architecture.md) | Layer design |
| [video/reader.md](video/reader.md) | VideoReader |
| [video/metadata.md](video/metadata.md) | Metadata probing |
| [video/validation.md](video/validation.md) | Validator |
| [video/streaming.md](video/streaming.md) | VideoStream |
| [video/sampling.md](video/sampling.md) | Frame sampling |
| [video/cache.md](video/cache.md) | Caching |
| [video/registry.md](video/registry.md) | Registry / discovery / index |

### Perception

| Document | Description |
|----------|-------------|
| [perception/README.md](perception/README.md) | Perception layer index |
| [perception/architecture.md](perception/architecture.md) | Layer design |
| [perception/mediapipe.md](perception/mediapipe.md) | MediaPipe isolation |
| [perception/models.md](perception/models.md) | Canonical landmarks |
| [perception/validation.md](perception/validation.md) | Validator |
| [perception/cache.md](perception/cache.md) | Cache |
| [perception/registry.md](perception/registry.md) | Registry |
| [perception/configuration.md](perception/configuration.md) | YAML config |

### Geometry

| Document | Description |
|----------|-------------|
| [geometry/README.md](geometry/README.md) | Geometry engine index |
| [geometry/architecture.md](geometry/architecture.md) | Layer design |
| [geometry/angles.md](geometry/angles.md) | Joint angles |
| [geometry/vectors.md](geometry/vectors.md) | Vectors & distances |
| [geometry/orientation.md](geometry/orientation.md) | Orientation |
| [geometry/normalization.md](geometry/normalization.md) | Scale/translation |
| [geometry/validation.md](geometry/validation.md) | Validator |
| [geometry/registry.md](geometry/registry.md) | Registry |
| [geometry/statistics.md](geometry/statistics.md) | Statistics |

### Features

| Document | Description |
|----------|-------------|
| [features/README.md](features/README.md) | Feature engineering index |
| [features/architecture.md](features/architecture.md) | Layer design |
| [features/schemas.md](features/schemas.md) | Feature schemas |
| [features/extractors.md](features/extractors.md) | Extractors |
| [features/normalization.md](features/normalization.md) | Normalization |
| [features/validation.md](features/validation.md) | Validation |

### Sequences

| Document | Description |
|----------|-------------|
| [sequences/README.md](sequences/README.md) | Temporal sequence index |
| [sequences/architecture.md](sequences/architecture.md) | Layer design |
| [sequences/builder.md](sequences/builder.md) | Window builder |
| [sequences/padding.md](sequences/padding.md) | Padding and masks |
| [sequences/batching.md](sequences/batching.md) | Mini-batching |
| [sequences/validation.md](sequences/validation.md) | Validation |

### Models

| Document | Description |
|----------|-------------|
| [models/README.md](models/README.md) | Baseline RNN training platform |
| [models/baseline-rnn.md](models/baseline-rnn.md) | Architecture |
| [models/training.md](models/training.md) | Training loop |
| [models/evaluation.md](models/evaluation.md) | Evaluation / predict |
| [models/metrics.md](models/metrics.md) | Metrics |

### Research

| Document | Description |
|----------|-------------|
| [`research/README.md`](../research/README.md) | Research workflow and rules |
| [`research/citations.bib`](../research/citations.bib) | Bibliography |

### Cursor agent knowledge base

| Document | Description |
|----------|-------------|
| [`.cursor/SKILLS.md`](../.cursor/SKILLS.md) | Agent entry point |
| [`.cursor/rules/`](../.cursor/rules/) | Domain rules 00–23 |

### Operational themes (detailed in Cursor rules + idea.md)

| Theme | Primary doc |
|-------|-------------|
| Deployment | [`.cursor/rules/18-deployment.md`](../.cursor/rules/18-deployment.md) · `idea.md` §28 |
| Monitoring | [`.cursor/rules/19-monitoring.md`](../.cursor/rules/19-monitoring.md) · `idea.md` §30 |
| Security | [`.cursor/rules/16-security.md`](../.cursor/rules/16-security.md) · `idea.md` §§32–33 |
| Testing | [`.cursor/rules/13-testing.md`](../.cursor/rules/13-testing.md) · [quality.md](quality.md) |
| Performance | [`.cursor/rules/17-performance.md`](../.cursor/rules/17-performance.md) |

### Validation

| Document | Description |
|----------|-------------|
| [VALIDATION-REPORT-governance-v1.md](VALIDATION-REPORT-governance-v1.md) | Governance upgrade validation |

---

## Authority chain (short)

```text
idea.md → ADR → ARCHITECTURE/ROADMAP → Cursor rules → code
```

Full prose: [governance.md](governance.md).

---

## Phase status snapshot

See [ROADMAP.md](ROADMAP.md). Phase 0–1 are complete; next phase starts only when authorized.
