# Batching

`SequenceBatcher` produces `SequenceBatch` with optional materialization to `[B][T][D]`.

- Mini-batches via `batch_size`  
- Length-aware sort + bucket boundaries  
- Within-batch re-alignment of pad length  
