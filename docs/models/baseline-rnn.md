# Baseline RNN

Vanilla `nn.RNN` classifier (unidirectional only in Phase 8).

| Hyperparameter | Config path |
|----------------|-------------|
| hidden size | `train.model.hidden_size` |
| layers | `train.model.num_layers` |
| dropout | `train.model.dropout` |
| activation | `train.model.nonlinearity` (`tanh` \| `relu`) |
| batch first | `train.model.batch_first` |
| device | `train.device` (`cpu` \| `cuda` \| `auto`) |

**Explicitly not implemented:** Bi-LSTM, Attention, CTC, Transformers.
