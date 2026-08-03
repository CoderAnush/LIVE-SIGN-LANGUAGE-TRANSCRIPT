# Roadmap

**Project:** SignVerse AI  
**Authority:** Phase definitions in [`idea.md`](../idea.md) are binding. This page is a navigation index.

---

## Status at a glance

| Phase | Name | Status |
|-------|------|--------|
| 0 | Repository Foundation | **Complete** — [report](phases/phase-0.md) |
| 1 | Dataset Foundation | **Complete** — [report](phases/phase-1.md) |
| 2 | Annotation & Dataset Abstraction | **Complete** — [report](phases/phase-2.md) |
| 3 | Video Processing Infrastructure | **Complete** — [report](phases/phase-3.md) |
| 4 | Computer Vision Perception Layer | **Complete** — [report](phases/phase-4.md) |
| 5 | Skeletal Geometry Engine | **Complete** — [report](phases/phase-5.md) |
| 6 | Feature Engineering Engine | **Complete** — [report](phases/phase-6.md) |
| 7 | Baseline RNN | Not started |
| 8 | Bi-LSTM | Not started |
| 9 | Attention | Not started |
| 10 | CTC Decoder | Not started |
| 11 | Language Model / Grammar | Not started |
| 12 | Inference ONNX / TensorRT | Not started |
| 13 | React Web Application | Not started |
| 14 | Speech Synthesis | Not started |
| 15 | Database & Authentication | Not started |
| 16 | MLOps Hardening | Not started |
| 17 | Monitoring & Logging Hardening | Not started |
| 18 | Production Deployment (K8s + NGINX) | Not started |
| 19 | Hardening & v1 Release Readiness | Not started |

Detailed objectives, files, success and exit criteria: **`idea.md` Phase 0–19 sections**.

---

## Model path (phases 7–11)

Locked Version 1.0 ([ADR-003](adr/ADR-003-bilstm-roadmap.md), [ARCHITECTURE freeze](ARCHITECTURE.md#version-10-architecture-freeze)):

```text
Baseline RNN → Bi-LSTM → Attention → CTC → Language Model
```

---

## How phases are run

Mandatory ritual: [`.cursor/rules/20-phase-rules.md`](../.cursor/rules/20-phase-rules.md).

Reports: [phases/README.md](phases/README.md) · template [phases/template.md](phases/template.md).

---

## Future versions

- Version 2+ themes: [`.cursor/rules/23-future-roadmap.md`](../.cursor/rules/23-future-roadmap.md)  
- Research process: [`research/README.md`](../research/README.md)  

---

## Related

- [Governance](governance.md)  
- [Index](index.md)  
- [Quality](quality.md)  
- [idea.md](../idea.md)  
