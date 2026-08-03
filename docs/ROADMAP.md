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
| 7 | Temporal Sequence Engine | **Complete** — [report](phases/phase-7.md) |
| 8 | Baseline RNN Training Platform | **Complete** — [report](phases/phase-8.md) |
| 9 | Bi-LSTM | Not started |
| 10 | Attention | Not started |
| 11 | CTC Decoder | Not started |
| 12 | Language Model / Grammar | Not started |
| 13 | Inference ONNX / TensorRT | Not started |
| 14 | React Web Application | Not started |
| 15 | Speech Synthesis | Not started |
| 16 | Database & Authentication | Not started |
| 17 | MLOps Hardening | Not started |
| 18 | Monitoring & Logging Hardening | Not started |
| 19 | Production Deployment (K8s + NGINX) | Not started |
| 20 | Hardening & v1 Release Readiness | Not started |

Detailed objectives, files, success and exit criteria: **`idea.md` Phase 0–19 sections**.

---

## Model path (phases 9–12)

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
