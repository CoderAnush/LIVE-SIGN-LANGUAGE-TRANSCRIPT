# Research Workspace

**Project:** SignVerse AI  
**Authority:** [`idea.md`](../idea.md) §§46–47; research must not silently replace Version 1.0 appointed architecture ([ADR-003](../docs/adr/ADR-003-bilstm-roadmap.md)).  

---

## Purpose

This directory holds **research process artifacts**: paper notes, experiment logs, benchmark tables, and citations. It is not a second codebase for product defaults.

| Path | Contents |
|------|----------|
| [`papers/`](papers/) | Paper summaries and review notes |
| [`experiments/`](experiments/) | Experiment plans and result write-ups |
| [`benchmarks/`](benchmarks/) | Benchmark definitions and published tables |
| [`notes/`](notes/) | Working notes, spikes, meeting capture |
| [`citations.bib`](citations.bib) | BibTeX bibliography |

Product training code remains under `src/signverse/` when phases authorize it. Research-only code belongs on `research/*` git branches, not as default production paths.

---

## Research workflow

```mermaid
flowchart TD
  Q[Research question] --> L[Literature review]
  L --> H[Hypothesis]
  H --> D[Design experiment]
  D --> R[Run offline]
  R --> M[Metrics vs baselines]
  M --> W{Promote?}
  W -->|No| N[Document negative result]
  W -->|Yes evidence| ADR[ADR + idea.md DDR]
  ADR --> P[Product phase integration]
```

1. Frame a question tied to SignVerse goals (WER, latency, features, LM quality).  
2. Review related work; file notes under `papers/`.  
3. Register an experiment folder under `experiments/YYYY-MM-DD-short-name/`.  
4. Use fixed dataset versions and feature schemas (`idea.md` REQ-EVAL-002).  
5. Compare against the appointed Bi-LSTM path baseline for fair evaluation.  
6. Publish tables under `benchmarks/`.  
7. Promotion into production defaults requires **Accepted ADR** + `idea.md` update.

---

## Paper review process

For each paper under `papers/`:

1. Create `papers/YYYY-short-slug.md`  
2. Sections: citation, problem, method, datasets, metrics, relevance to SignVerse, risks, open questions  
3. Add BibTeX key to `citations.bib`  
4. Tag relevance: `features | encoder | ctc | lm | systems | privacy`  

Do not dump PDFs into git unless license allows and size is acceptable; prefer links + notes.

---

## Experiment logging

Each experiment directory contains at minimum:

| File | Purpose |
|------|---------|
| `README.md` | Hypothesis, setup, data version, seeds |
| `config_snapshot.yaml` | Frozen hyperparameters (copy, not live secret) |
| `metrics.json` | Primary numbers |
| `notes.md` | Unexpected behaviors |

MLflow run IDs (when available) must be recorded. Never commit large checkpoints here; point to `artifacts/` or external store.

---

## Benchmark methodology

| Rule | Detail |
|------|--------|
| Dataset version | Frozen per comparison |
| Feature schema | Same version across systems under test |
| Split | No peeking on holdout |
| Seeds | Reported; multi-seed when claims are strong |
| Latency | Hardware tier labeled (CPU / Ref GPU) |
| Fairness | Same preprocessing path when claiming model-only wins |

Release-oriented benchmarks for product use `artifacts/eval/` and Phase 19 reports; this tree holds research-facing copies/summaries.

---

## Reproducibility rules

1. Record git commit hash and config hash.  
2. Record dataset + feature schema versions.  
3. Prefer deterministic scripts invoked from the package.  
4. Negative results are first-class documentation.  
5. No replacement of Bi-LSTM appointment without ADR (Version 1 freeze).  
6. Privacy: no raw personal videos committed; ephemeral research copies stay off git.  

---

## Relationship to product docs

| Doc | Role |
|-----|------|
| [`idea.md`](../idea.md) | Binding roadmap |
| [`docs/adr/`](../docs/adr/) | Decisions to promote methods |
| [`.cursor/rules/23-future-roadmap.md`](../.cursor/rules/23-future-roadmap.md) | Post-v1 themes |
| [`docs/quality.md`](../docs/quality.md) | Engineering quality targets |

---

## Citations

Canonical BibTeX: [`citations.bib`](citations.bib).
