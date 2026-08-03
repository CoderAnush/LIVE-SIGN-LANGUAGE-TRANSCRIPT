# 01 — Project Overview

**Title:** SignVerse Project Overview  
**Purpose:** Explain the complete product so agents implement the right system.  
**Authority:** [`idea.md`](../../idea.md) §§1–8, 44–45.  
**Audience:** Engineers and Cursor agents onboarding mid-stream.

---

## 1. Purpose

Provide a complete product narrative: vision, mission, users, features, and success criteria—without replacing the binding specification in `idea.md`.

---

## 2. Responsibilities

This document helps agents:

- State what SignVerse **is** and **is not**.  
- Prioritize P0 work correctly.  
- Avoid reinventing the product as a letter classifier or chat app.  

---

## 3. Vision

SignVerse AI is the reference open architecture for **production continuous sign language transcription**: watch a person sign, model temporal structure, emit fluent natural language (and optional speech) under measurable latency, reliability, and privacy controls.

Target contexts:

- accessibility overlays for calls and classrooms  
- kiosk / reception scenarios  
- research benchmarking of continuous SLR/SLT  
- enterprise deployments with auth, audit, and SLAs  

---

## 4. Mission

Build a **production-ready, research-grade, enterprise-scale** platform that converts live sign language video into grammatically correct natural language in real time, demonstrating excellence across CV, DL, backend, frontend, MLOps, deployment, testing, and documentation.

Cross-ref: `idea.md` §2.

---

## 5. Objectives

| Priority | Objective |
|----------|-----------|
| P0 | Continuous transcription (not isolated letters) |
| P0 | Realtime webcam inference |
| P0 | Bi-LSTM + Attention + CTC + language model path |
| P0 | REST + WebSocket APIs |
| P0 | Deployable Compose/K8s path |
| P1 | Grammar-corrected text quality and optional TTS |
| P1 | MLflow + DVC reproducibility |
| P1 | High test coverage and typing |
| P2 | Multi language packs / TensorRT SKUs |
| P3 | Multi-signer productization |

---

## 6. Target users

| Persona | Needs |
|---------|--------|
| **Signer / end user** | Low-latency trustworthy transcript, privacy clarity |
| **Accessibility operator** | Session controls, language pack selection |
| **ML engineer** | Train/eval/export reproducible pipelines |
| **Backend engineer** | Clear service boundaries, contracts, observability |
| **Frontend engineer** | Typed API/WS clients, accessible UI |
| **SRE / DevOps** | Health, metrics, K8s manifests, rollbacks |
| **Researcher** | Metrics, ablations, honest split policy |

Primary v1 scientific focus: **ASL continuous path** to English text (architecture remains pack-ready).

---

## 7. Expected outputs

| Output | Description |
|--------|-------------|
| Partial transcript | Live, revisable text while signing continues |
| Final transcript | Committed segments after endpointing |
| Corrections | User or system post-edits |
| Optional audio | TTS of finals |
| Session metadata | Model versions, privacy mode, timings |
| Eval reports | Gloss WER, text WER/BLEU, latency JSON |
| Model packages | Checkpoints + vocab + feature schema + card |
| Deployables | Containers, manifests, dashboards |

---

## 8. Major features (product)

1. Live webcam continuous transcription session  
2. Holistic landmark perception (pose, hands, face)  
3. Temporal sequence modeling (roadmap Phases 7–10)  
4. CTC continuous decoding  
5. Grammar / LM postprocessing  
6. REST management APIs  
7. WebSocket streaming protocol  
8. React realtime client  
9. Optional speech synthesis  
10. Model listing / version selection  
11. Offline batch jobs (worker)  
12. Auth and durable storage (phased)  
13. Experiment tracking and dataset versioning  
14. Production monitoring and deployment  

---

## 9. Success criteria (v1 program)

From `idea.md` §44 (summary):

1. Live webcam continuous transcription works in web app.  
2. Pipeline implements Holistic → Bi-LSTM → Attention → CTC → LM.  
3. Stable `/v1` REST + WS contracts.  
4. Grammar-aware finals; optional TTS.  
5. Tracked train/eval with MLflow + DVC versions.  
6. Compose + Kubernetes deploy paths.  
7. Monitoring + structured logging.  
8. Security/privacy baselines.  
9. Coverage and quality gates.  
10. Documentation complete vs `idea.md`.  

Phase success is **local** to phase exit criteria; program success requires the list above.

---

## 10. Rules

1. Do not shrink the product to image classification.  
2. Do not expand into full video-conference platforms (out of scope).  
3. Treat gloss as intermediate, text as user-facing output after Phase 11.  
4. Respect ephemeral media default in all UX and storage choices.  
5. Prefer pack/versioned models over a single unversioned `.pt` file.  

---

## 11. Best practices

- When implementing a feature, name the REQ IDs it satisfies in the PR body.  
- Keep README thin; put binding detail in `idea.md`.  
- Demo scripts must call packaged APIs, not reimplement the pipeline.  

---

## 12. Examples

**In scope user story**

> As a user, I start a session in the browser, sign continuously, and see partial text update then finalize into grammatical English segments.

**Out of scope user story**

> As a user, I take a photo of a hand shape and get letter “A”.

---

## 13. Cross-references

| Topic | Doc |
|-------|-----|
| Goals & NFRs | `idea.md` §§4–6 |
| Out of scope | `idea.md` §8 |
| Roadmap | `20-phase-rules.md`, `idea.md` phases 0–19 |
| Future | `23-future-roadmap.md` |
