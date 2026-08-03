# 23 — Future Roadmap

**Title:** SignVerse Future Roadmap (Post-v1)  
**Purpose:** Capture intentional future directions without contaminating the locked v1 architecture.  
**Authority:** Exploratory relative to [`idea.md`](../../idea.md) §46–47; **not** an authorization to replace DDR-007 et al. without new DDRs.  

---

## 1. Purpose

Document version 2+, research migrations, and product expansions so agents do not invent random futures mid-phase—and so product leadership can plan beyond v1.0.

**Critical rule:** Items here are **candidates**. Promoting any item that conflicts with v1 appointed tech requires a DDR amendment in `idea.md` first.

---

## 2. Responsibilities

- Version themes (v2, v3, …)  
- Transformer migration considerations  
- GNN / multimodal / edge / mobile / cloud / federated topics  
- Guardrails for research branches  

---

## 3. Version themes

### Version 1.x (current program)

- ASL continuous path  
- Bi-LSTM + Attention + CTC + LM  
- REST/WS + React  
- Compose + K8s  
- MLflow + DVC  
- ONNX / optional TensorRT  

See phases 0–19 in `idea.md`.

### Version 2

Themes:

| Theme | Description |
|-------|-------------|
| Multi language packs | Additional SL packs with pack-local vocab/models |
| Stronger LM | Improved gloss→text neural systems |
| Mobile PWA | Installable responsive app; not necessarily native |
| Quality | Better signer generalization, domain packs (education, medical **assistive** with governance) |
| Ops | HA patterns, multi-region docs |

### Version 3

Themes:

| Theme | Description |
|-------|-------------|
| Multiparty sessions | Multiple cameras/signers |
| Enterprise SSO | SAML/OIDC DDR |
| Federated evaluation | Shared metrics without raw data exchange |
| Advanced packs | Domain vocabulary marketplaces |

### Version 4+

- First-class on-device SKUs  
- Auto TRT build matrices  
- Possibly appointed architecture upgrades if evidence warrants  

---

## 4. Transformer migration

### Candidate

Replace or hybridize Bi-LSTM encoders with Transformer / Conformer temporal models.

### Preconditions (all required)

1. Empirical WER + latency study vs Bi-LSTM on frozen holdouts  
2. Streaming attention / chunking design for partials  
3. DDR superseding or extending DDR-007  
4. Export path ONNX/TRT proven  
5. Feature schema compatibility plan  

### Agent rule

Do **not** implement production Transformers during v1 phases 7–11 unless user explicitly opens a research track and accepts it will not silently replace defaults.

---

## 5. Graph Neural Networks

### Candidate

Model hand graph structure (joints as nodes) with spatiotemporal GNNs.

### Fit

Potential research baseline under `signverse.ml.baselines` / `research/*`.

### Preconditions

- Clear graph construction from landmarks  
- Compare to Holistic+Bi-LSTM baseline fairness  
- Latency analysis for realtime  

---

## 6. Multimodal models

### Candidate

Fuse RGB video embeddings with landmarks, depth, or audio (non-spoken cues).

### Risks

- Privacy (richer biometrics)  
- Compute cost  
- Dataset availability  

### Policy

Landmarks-first remains v1. Multimodal fusion only with PRIV DDRs and retention policy updates.

---

## 7. Edge deployment

### Candidate

Jetson/NPUs with TensorRT engines as first-class packs.

### Needs

- Device-specific build CI  
- Quantization accuracy gates  
- Offline language packs  

Aligns with DDR-013 direction but expands ops matrix.

---

## 8. Mobile application

### Candidate

Native iOS/Android clients.

### v1 stance

Responsive web first (`idea.md` out of scope for native).  

### Future needs

- Mobile camera pipelines  
- On-device or edge inference choice  
- App store privacy disclosures  

---

## 9. Cloud inference

### Candidate

Managed GPU inference endpoints, autoscaling queues, multi-tenant SaaS.

### Needs

- Hard multi-tenant isolation  
- Per-tenant rate limits and cost controls  
- Data residency options  
- Stronger auth (SSO)  

---

## 10. Federated learning

### Candidate

Train across institutions without centralizing raw video.

### Challenges

- Non-IID signers  
- Feature-level vs video-level federation  
- Legal agreements  

Status: research only until multi-partner demand + DDR series.

---

## 11. Research branch policy

| Branch | Production merge requirement |
|--------|-------------------------------|
| `research/*` | Optional code; not default path |
| Baseline modules | Cannot overwrite appointed encoder without DDR |
| Metrics honesty | Same data version comparisons |

Publish findings under `docs/research/`.

---

## 12. Rules

1. Do not treat this file as permission to break v1 DDR locks.  
2. Cross-link new DDRs when promoting a future item.  
3. Prefer extensibility (ports, language packs) today over speculative frameworks.  
4. Keep privacy defaults when expanding modalities.  

---

## 13. Best practices

- Timebox research spikes.  
- Capture negative results (what failed).  
- Revisit roadmap each major release.  

---

## 14. Examples

**Valid research PR title**

```text
research: conformer encoder ablation vs bilstm on toy+val (non-default)
```

**Invalid mid-phase-8 change**

```text
replace Bi-LSTM with ViT as production default without DDR
```

---

## 15. Cross-references

- idea.md §§46–47  
- Model locks: `04-deep-learning.md`  
- Decision process: `22-decision-log.md`  
- Skills future update: `.cursor/SKILLS.md` §13  
