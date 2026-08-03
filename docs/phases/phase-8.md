# Phase 8 — Baseline RNN Training Platform

**Status:** Complete  
**Phase ID:** 8  
**Package version:** 0.9.0  
**Dates:** 2026-08-04  
**Authority:** Implementation brief (Baseline RNN); benchmarking only  
**Related:** [docs/models/](../models/README.md)

---

## 1. Objectives

First trainable model platform: vanilla RNN sequence classifier over `TemporalSequence`, with trainer, metrics, checkpoints, export interfaces, and CLI. Establishes the baseline future architectures must beat.

---

## 2. Architecture

```text
TemporalSequence
      ↓
 BaselineRNN (vanilla RNN → class logits)
      ↓
 Trainer / Evaluator / Predictor / Checkpoints / Export

Backends:
  pure  — pure-Python BPTT + Adam (CI default when torch absent)
  torch — PyTorch nn.RNN path when signverse[ml] installed
  auto  — prefer torch if available
```

CLI: `signverse {train,evaluate,predict,export,model-info}`

---

## 3. Files created

`src/signverse/models/**`, `configs/models/baseline_rnn.yaml`, CLI, docs, tests, phase report.

## 4. Files modified

Version 0.9.0 surfaces; README/ROADMAP/ARCHITECTURE/index/CHANGELOG; `pyproject.toml` `ml` extra.

---

## 5. Tests & quality

```text
pytest                              # 98 passed
ruff check src tests apps           # clean
mypy src/signverse/models           # Success: 28 source files
python -m signverse train --epochs 2
python -m signverse version         # 0.9.0
```

---

## 6. Known limitations

- Classification over fixed windows (not CTC continuous alignment).  
- Pure backend uses single-layer BPTT (multi-layer forces pure path layer=1).  
- Torch path requires network install of PyTorch; CI uses pure.  
- ONNX/TorchScript are export interfaces on the torch graph only.  

---

## 7. Exit criteria

Complete baseline RNN training platform with metrics and checkpoints. No Bi-LSTM / Attention / CTC.

## 8. Next phase

Do **not** begin Phase 9 (Bi-LSTM) until authorized.
