# ADR-002 — MediaPipe Holistic for Perception

**Status:** Accepted  
**Date:** 2026-08-03  
**Deciders:** SignVerse architecture / ML  
**Tags:** perception, computer-vision, mediapipe, features  
**Related DDR:** DDR-005 (`idea.md`)

---

## Status

**Accepted**

---

## Context

Continuous sign language recognition requires multi-channel visual evidence: hands (manual articulators), body pose (signing space), and facial non-manual markers. Feature extraction must run online (live sessions) and offline (dataset builds) with shared pure transforms (`idea.md` §16, REQ-FEAT-004).

Version 1.0 freezes the perception front-end choice so Phase 3+ work does not re-litigate the stack mid-implementation.

---

## Problem

Which perception front-end should produce landmarks / features for the v1 continuous pipeline?

---

## Alternatives

| Option | Summary | Pros | Cons |
|--------|---------|------|------|
| A. RGB-only CNN end-to-end | Learn features directly from pixels | Maximal model capacity | Heavy compute; harder streaming latency; opaque for debugging |
| B. MediaPipe Holistic | Pose + hands + face landmarks | Multichannel, practical latency, industry tooling | Landmark failure modes; versioning of feature schema required |
| C. OpenPose / alternative pose stacks | Classic multi-person pose | Mature literature | Weaker hand/face integration out of the box for this product path |
| D. Commercial closed SDK only | Vendor landmarks | Support contracts | Portability, cost, repo openness |

---

## Decision

**We will** use **MediaPipe Holistic** as the default perception engine for SignVerse AI Version 1.0.

Infrastructure adapters wrap MediaPipe; pure geometric normalization and feature assembly live outside the adapter (Clean Architecture ports).

Train/serve feature transforms must share pure functions; schemas are versioned (`feature_schema_version`).

---

## Consequences

### Positive

- Structured multichannel features suitable for Bi-LSTM/CTC path  
- Debuggable intermediate representation (landmarks)  
- Faster iteration than full RGB foundation models in early phases  

### Negative / costs

- Sensitivity to lighting, occlusion, framing  
- Must implement validity masks for missing hands (`REQ-FEAT-002`)  
- Dependency on MediaPipe release behavior  

### Neutral / follow-ups

- Replacing Holistic requires an Accepted ADR + DDR amendment  
- Multimodal RGB fusion remains a Version 2+ research candidate ([future roadmap](../../.cursor/rules/23-future-roadmap.md))  

---

## References

- [`idea.md`](../../idea.md) §16, Phase 3, DDR-005  
- [Feature engineering rules](../../.cursor/rules/06-feature-engineering.md)  
- [Architecture freeze](../ARCHITECTURE.md#version-10-architecture-freeze)  

---

## Review history

| Date | Reviewer / role | Action | Notes |
|------|-----------------|--------|-------|
| 2026-08-03 | Architecture / ML | Accepted | Governance upgrade; mirrors DDR-005 |
