# ADR-003 — Model Roadmap: RNN → Bi-LSTM → Attention → CTC

**Status:** Accepted  
**Date:** 2026-08-03  
**Deciders:** SignVerse architecture / ML  
**Tags:** deep-learning, bilstm, ctc, attention, version-1-freeze  
**Related DDR:** DDR-006, DDR-007, DDR-008 (`idea.md`)

---

## Status

**Accepted**

---

## Context

SignVerse needs a progressive, debuggable continuous recognition model path that supports:

- Temporal modeling over landmark/feature sequences  
- Alignment-free continuous gloss labeling  
- Live partial hypotheses and finals  
- Export to ONNX / optional TensorRT (DDR-013)  

Version 1.0 freezes the **appointed production encoder family** and **continuous objective**. Research may still implement non-default baselines on `research/*` branches without replacing defaults.

---

## Problem

What ordered model roadmap and production appointments apply for Version 1.0 continuous recognition?

---

## Alternatives

| Option | Summary | Pros | Cons |
|--------|---------|------|------|
| A. Incremental: Baseline RNN → Bi-LSTM → Attention → CTC → LM | Curriculum of capability | Debuggable; solid continuous SLR practice | Not SOTA Transformers day one |
| B. Jump to Transformers / Conformer as production encoder | Modern sequence SOTA potential | Potentially higher accuracy long-term | Harder streaming; blows v1 simplicity; premature without freeze evidence |
| C. HMM hybrid classical stack | Interpretable classic ASR analogy | Theory depth | Less aligned with PyTorch product path and team velocity |

---

## Decision

**We will** implement continuous recognition along this **locked Version 1.0 path**:

```text
MediaPipe Holistic
  → Feature Engineering
  → Temporal Buffer / Sequence Windows
  → Bi-LSTM          (production encoder after Phase 8; Baseline RNN is Phase 7 scaffold)
  → Attention
  → CTC Decoder
  → Language Model / Grammar Correction
  → Transcript events
  → Optional Speech Synthesis
```

Phased delivery in `idea.md`:

| Phase | Capability |
|-------|------------|
| 7 | Baseline RNN (train/eval discipline) |
| 8 | Bi-LSTM (appointed encoder) |
| 9 | Attention |
| 10 | CTC Decoder |
| 11 | Language Model / grammar |

**Explicit Version 1.0 prohibition:** Transformer-based **production encoder replacement** is **not allowed** during Version 1 unless approved through a new **Accepted ADR** that supersedes this record **and** an `idea.md` DDR amendment. Transformer explorations belong to Version 2 / research tracks ([future roadmap](../../.cursor/rules/23-future-roadmap.md)).

PyTorch remains the primary training framework (DDR-006). CTC is the appointed continuous alignment objective from Phase 10 (DDR-008).

---

## Consequences

### Positive

- Clear agent scope per phase  
- Continuous path testability (shapes, CTC collapse, ablations)  
- Avoids architecture thrash during product build  

### Negative / costs

- May lag literature mid-v1 accuracy claims vs large Transformers  
- Requires disciplined feature schema versioning  

### Neutral / follow-ups

- Attention configuration (heads, type) is tactical within this ADR  
- Beam vs greedy decode for live path remains a later tuning ADR if needed  

---

## References

- [`idea.md`](../../idea.md) §§20–21, Phases 7–11, DDR-006/007/008  
- [Deep learning rules](../../.cursor/rules/04-deep-learning.md)  
- [Architecture freeze](../ARCHITECTURE.md#version-10-architecture-freeze)  
- [Quality metrics](../quality.md)  

---

## Review history

| Date | Reviewer / role | Action | Notes |
|------|-----------------|--------|-------|
| 2026-08-03 | Architecture / ML | Accepted | Version 1 model freeze for governance upgrade |
