# 07 — Model Training

**Title:** SignVerse Training Pipeline Rules  
**Purpose:** Standardize how models are trained, tracked, checkpointed, and evaluated.  
**Authority:** [`idea.md`](../../idea.md) §§21–22, 29; REQ-MODEL-005; DDR-012.  

---

## 1. Purpose

Ensure every training run is config-driven, reproducible, tracked, and produce artifacts suitable for registry and export.

---

## 2. Responsibilities

- Define train loop structure, optimizers, schedulers, losses, metrics, MLflow/TensorBoard usage, checkpoint policy.  

---

## 3. Training pipeline overview

```mermaid
flowchart LR
  CFG[configs/train/*.yaml] --> ENT[signverse train]
  ENT --> DATA[DataLoader]
  ENT --> MOD[Build model]
  ENT --> OPT[Optimizer scheduler]
  DATA --> LOOP[Epoch loop]
  MOD --> LOOP
  OPT --> LOOP
  LOOP --> VAL[Validate]
  VAL --> CKPT[Checkpoint]
  LOOP --> MLF[MLflow]
  VAL --> MLF
  CKPT --> REG[Registry candidate]
```

Entry points (target):

```text
signverse train --config configs/train/<recipe>.yaml
signverse evaluate --config ... --checkpoint ...
```

No untracked notebook as source of truth.

---

## 4. Config requirements

Every recipe includes:

| Section | Examples |
|---------|----------|
| data | dataset_id, feature_schema_version |
| model | architecture name + hyperparameters |
| train | seed, epochs, batch_size, amp, grad_clip |
| optim | name, lr, weight_decay |
| sched | type + params |
| loss | ctc / interim losses |
| metrics | monitor key for best checkpoint |
| paths | artifacts subdir |
| tracking | mlflow experiment name, tensorboard flag |

---

## 5. Optimizers

| Default direction | Notes |
|-------------------|-------|
| AdamW | default for Phases 7–11 |
| Learning rate | config-driven; log to MLflow |
| Weight decay | on parameters excluding norms/biases if so documented |

Do not silently switch to SGD without config + experiment note.

---

## 6. Schedulers

Supported patterns:

- cosine annealing  
- reduce on plateau (monitor val metric)  
- constant LR for debugging overfits  

Scheduler step timing (per epoch vs per step) must be documented in recipe.

---

## 7. Losses

| Phase | Loss |
|-------|------|
| 7 early experiments | CE or interim frame losses if used for baseline scaffolding |
| 10+ continuous | **CTC** (`REQ-MODEL-004`) |

Rules:

- `zero_infinity=True` recommended for CTC.  
- Log train/val loss each epoch.  
- Never mix unlabeled shapes; assert `log_probs` layout (T,N,C) vs (N,T,C) explicitly when calling CTC.  

---

## 8. Metrics

| Metric | When |
|--------|------|
| loss | always |
| gloss WER | continuous decode available |
| token accuracy | diagnostic |
| text WER / BLEU / chrF | after LM Phase 11 |
| epoch time, samples/sec | always log |

Evaluation shares pure decode code with inference.

---

## 9. TensorBoard

- Optional `train.tensorboard: true`.  
- Write under `artifacts/tb/<run_id>/` (gitignored).  
- Scalars: loss, lr, WER.  
- Do not log images of users by default (privacy).  

---

## 10. MLflow experiment tracking

Mandatory direction from MLOps phase; earlier phases may log lightweight.

Always log:

- params (flattened config)  
- metrics per epoch  
- artifacts: best checkpoint pointer, config snapshot, metrics JSON  
- tags: git commit, dataset version, feature schema  

`REQ-MLOPS-001`: production models need model cards.

---

## 11. Checkpoint policy

| Event | Action |
|-------|--------|
| Every N epochs | save `checkpoint_epoch{E}.pt` |
| New best monitor | save/overwrite `best.pt` |
| Final epoch | save `last.pt` |
| Crash | rely on last periodic checkpoint |

Checkpoint payload minimum: model, optimizer, epoch, best_metric, config dict, schema versions.

Retention: keep best + last; prune intermediates via script when disk tight.

---

## 12. Rules

1. Training code under `src/signverse/ml/` (+ thin `scripts/`).  
2. Seeds set before model init and data shuffle.  
3. Grad clip when configured.  
4. Single monitor metric elects `best.pt`.  
5. No dataset download inside train loop without explicit prior phase setup.  
6. GPU tests marked `@pytest.mark.gpu`.  

---

## 13. Best practices

- Smoke train 1 epoch on toy data in CI (Phase 16).  
- Use gradient accumulation for large effective batch.  
- Validate exportability periodically, not only at program end.  

---

## 14. Examples

```yaml
# configs/train/bilstm_attention_ctc.yaml
train:
  seed: 42
  epochs: 50
  batch_size: 8
  amp: true
  grad_clip: 1.0
  monitor: val_gloss_wer
  monitor_mode: min
optim:
  name: adamw
  lr: 0.001
  weight_decay: 0.01
sched:
  name: cosine
  t_max: 50
loss:
  name: ctc
  blank_index: 0
tracking:
  mlflow_experiment: signverse-continuous
  tensorboard: true
```

---

## 15. Cross-references

- Models: `04-deep-learning.md`  
- Data: `05-datasets.md`  
- Metrics defs: `idea.md` §22  
- MLOps deploy: `18-deployment.md`, `idea.md` §29  
