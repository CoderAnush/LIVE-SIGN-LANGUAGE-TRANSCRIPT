# 04 — Deep Learning Conventions

**Title:** SignVerse Deep Learning Standards  
**Purpose:** Constrain model code, training-time conventions, and the appointed continuous recognition architecture.  
**Authority:** [`idea.md`](../../idea.md) §§20–22; DDR-006, DDR-007, DDR-008; REQ-MODEL-*.  

---

## 1. Purpose

Ensure continuous SLR/SLT models are implemented consistently, reproducibly, and in the order locked by the model roadmap.

---

## 2. Responsibilities

- Specify Bi-LSTM, Attention, CTC, checkpointing, AMP, seeds, and registry practices.  
- Prevent unauthorized architecture swaps (e.g., production Transformers without DDR).  

---

## 3. Appointed model roadmap

```text
Phase 7  Baseline RNN
Phase 8  Bi-LSTM          ← production encoder family
Phase 9  Attention
Phase 10 CTC Decoder      ← continuous alignment objective
Phase 11 Language Model / grammar correction
```

**Rules:**

- After Phase 8, production encoder **SHALL** be Bi-LSTM (REQ-MODEL-003).  
- After Phase 10, continuous objective **SHALL** be CTC (REQ-MODEL-004).  
- PyTorch is primary training framework (REQ-MODEL-001).  
- Research alternatives live under `research/*` or `signverse.ml.baselines`, never silently replace defaults.

---

## 4. Bi-LSTM architecture conventions

### 4.1 Structural expectations

| Piece | Guidance |
|-------|----------|
| Input | `(batch, time, feat_dim)` float32/16 features |
| Encoder | `nn.LSTM(..., bidirectional=True, batch_first=True)` or equivalent |
| Depth | Config-driven `num_layers`, not hardcoded |
| Hidden | Config-driven `hidden_size` |
| Dropout | Between layers when `num_layers > 1` |
| Output | Project to vocab logits `(batch, time, vocab)` for CTC |

### 4.2 Masking / lengths

- Always thread `input_lengths` when padding is used.  
- Pack/pad correctly; never assume full-length valid timesteps for all samples.

```python
class BiLSTMEncoder(nn.Module):
    """Bidirectional LSTM encoder for continuous sign features."""

    def forward(
        self, x: torch.Tensor, lengths: torch.Tensor
    ) -> torch.Tensor:
        """Return encoder outputs (B, T, 2H) or projected states."""
        ...
```

---

## 5. Attention conventions

- Apply attention over encoder outputs **after** Bi-LSTM.  
- Document whether attention is multi-head, additive, or location-aware in the model card.  
- Ensure numerical stability (mask padded steps with `-inf` before softmax).  
- Attention weights must be unit-tested for sum≈1 on unmasked positions.

---

## 6. CTC conventions

| Item | Rule |
|------|------|
| Blank index | Explicit constant, usually `0`; stored in vocab meta |
| Loss | `nn.CTCLoss(blank=..., zero_infinity=True)` or documented equivalent |
| Targets | 1-D concatenated targets + `target_lengths` (PyTorch style) |
| Decode | Greedy mandatory; beam optional with config |
| Collapse | Standard CTC collapse (remove blanks, collapse repeats) |

Unit-test collapse on hand-crafted sequences.

---

## 7. Model structure and packaging

Recommended layout (introduced in model phases):

```text
src/signverse/ml/
  models/
    baseline_rnn.py
    bilstm.py
    attention.py
    bilstm_attention.py
  losses/
    ctc.py
  decode/
    ctc.py
  language/
    ...
  export/
    onnx.py
```

**Each production model package includes:**

- weights / export graph  
- `vocab.json`  
- `feature_schema_version`  
- config YAML snapshot  
- model card markdown  

---

## 8. Coding standards for models

1. All modules subclass `nn.Module` with typed `forward`.  
2. No file path I/O inside `forward`.  
3. Device moves happen at call sites / runtime adapters, not random `.cuda()` inside layers.  
4. Hyperparameters come from config objects, not magic numbers.  
5. Log parameter counts at build time in train entrypoint.  

---

## 9. Checkpointing

| Policy | Default expectation |
|--------|---------------------|
| Save | Every N epochs + best on monitored metric |
| Contents | `model_state`, `optimizer_state`, `epoch`, `config`, `metric`, `git` if available |
| Name | `checkpoint_epoch{E}.pt`, `best.pt` |
| Load | Version-aware; fail on feature schema mismatch |

Never commit checkpoints to git; write under `artifacts/` or `models/` (gitignored).

---

## 10. Mixed precision

- Use `torch.cuda.amp` when GPU training enabled and config `train.amp: true`.  
- Keep CTC loss stability in mind; document if AMP disabled for CTC stages.  
- Always pair scaler with optional unscale for grad clip.

---

## 11. Seed management

```python
def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```

Config key: `train.seed`. Record seed in MLflow params.

`cudnn.deterministic` may be enabled for paper runs; note performance tradeoff.

---

## 12. Model registry

- MLflow registry or internal registry meta (DDR-012).  
- Production models referenced by **name + version**, not ad-hoc paths only.  
- Serving loads through `IModelRegistry.resolve`.  

---

## 13. Rules

1. Do not train without a YAML recipe under `configs/train/`.  
2. Do not change blank index silently between train and decode.  
3. Do not ship models without vocab + feature schema.  
4. Do not introduce production Transformers without DDR replacing DDR-007.  

---

## 14. Best practices

- Overfit a toy batch first (Phase 7+ technique) before large runs.  
- Track gloss WER alongside loss.  
- Keep train and inference feature extraction on the same pure transforms.  

---

## 15. Examples

**Config snippet**

```yaml
model:
  name: bilstm_attention_ctc
  hidden_size: 256
  num_layers: 3
  dropout: 0.2
  attention_heads: 4
  vocab_size: 512
  blank_index: 0
train:
  seed: 42
  amp: true
  grad_clip: 1.0
```

---

## 16. Cross-references

- Training ops: `07-model-training.md`  
- Features: `06-feature-engineering.md`  
- Inference export: `08-inference.md`  
- roadmap: `idea.md` §20  
