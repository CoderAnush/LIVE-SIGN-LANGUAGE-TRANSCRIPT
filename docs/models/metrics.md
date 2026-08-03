# Metrics

| Metric | Notes |
|--------|-------|
| Accuracy | Overall |
| Precision / Recall / F1 | Macro-averaged |
| Confusion matrix | `#classes × #classes` |
| Per-class accuracy | Diagonal / support |
| Loss curves | Via `TrainLogger` history |

Implemented in pure Python (`signverse.models.metrics`) without sklearn.
