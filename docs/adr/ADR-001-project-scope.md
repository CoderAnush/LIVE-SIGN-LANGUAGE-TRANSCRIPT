# ADR-001 — Continuous Sign Language Product Scope

**Status:** Accepted  
**Date:** 2026-08-03  
**Deciders:** SignVerse architecture / product  
**Tags:** product-scope, continuous-recognition, identity  
**Related DDR:** DDR-004, DDR-016 (`idea.md`)

---

## Status

**Accepted**

---

## Context

SignVerse AI is positioned as an industry-grade transcription platform (`idea.md` §§1–3). The repository historically contained an experimental isolated gesture / alphabet-class demo path that is architecturally void.

The engineering constitution forbids defining the product as frame-wise letter classification (Project Constitution; DDR-004). Implementation agents and contributors need a reviewable ADR that codifies **why continuous sign language transcription** is the product identity.

---

## Problem

What is the primary recognition paradigm for SignVerse AI v1, and what is explicitly out of product identity?

---

## Alternatives

| Option | Summary | Pros | Cons |
|--------|---------|------|------|
| A. Isolated static / alphabet product | Classify single frames or stills into letters/words | Easy demos; lots of open tutorials | Does not reflect continuous signing; poor sociotechnical fit; conflicts with mission |
| B. Continuous sequence transcription | Temporal modeling over live video → gloss → text | Matches real communication; research + product depth | Harder data, models, streaming contracts |
| C. Hybrid equal-class dual product | Ship letter demo and continuous path as peers | Marketing demos easy | Dual architectures, diluted identity, maintenance load |

---

## Decision

**We will** define SignVerse AI v1 as a **real-time continuous sign language transcription platform**.

Isolated alphabet or single-frame classifiers may exist only as **diagnostic** or bootstrap experiments and must **never** redefine architecture, APIs, or roadmap ownership.

The greenfield restart discards the experimental MobileNet letter demo path (DDR-016).

---

## Consequences

### Positive

- Clear mission for roadmap phases 0–19  
- Streaming contracts (partial/final) become first-class  
- Aligns research metrics (gloss WER, continuous eval) with product path  

### Negative / costs

- Requires sequence modeling, CTC, language postprocessing  
- Higher data and evaluation burden than letter demos  

### Neutral / follow-ups

- Language pack architecture remains multi-pack-ready; v1 scientific focus ASL continuous path  
- Agents must refuse letter-classifier “product” refactors unless a superseding ADR + `idea.md` amendment lands  

---

## References

- [`idea.md`](../../idea.md) §§1–3, 7–8, DDR-004, DDR-016  
- [Project overview (Cursor)](../../.cursor/rules/01-project-overview.md)  
- [Governance](../governance.md)  

---

## Review history

| Date | Reviewer / role | Action | Notes |
|------|-----------------|--------|-------|
| 2026-08-03 | Architecture | Accepted | Codifies constitution identity for governance upgrade |
