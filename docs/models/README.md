# Models — Baseline RNN Platform

**Phase:** 8  
**Package:** `signverse.models`  
**Version:** 0.9.0  

## Purpose

First trainable neural network for SignVerse: a **vanilla RNN** sequence classifier that consumes `TemporalSequence` and predicts sign classes. Establishes the benchmarking baseline for later Bi-LSTM / Attention / CTC phases.

```text
TemporalSequence → BaselineRNN → class logits → metrics / checkpoints
```

## CLI

```bash
signverse train -o artifacts/train_result.json
signverse evaluate -k artifacts/checkpoints/baseline_rnn/best.pt
signverse predict -k artifacts/checkpoints/baseline_rnn/best.pt
signverse export -k artifacts/checkpoints/baseline_rnn/best.pt -o model.pt -b pytorch
signverse model-info
```

## Docs

[baseline-rnn](baseline-rnn.md) · [training](training.md) · [evaluation](evaluation.md) · [metrics](metrics.md)

## Dependency

```bash
# Optional PyTorch acceleration
pip install 'signverse[ml]'

# Pure backend trains without torch (CI default when torch absent)
signverse train --epochs 5
```

Config `train.backend`: `auto` | `pure` | `torch`.
