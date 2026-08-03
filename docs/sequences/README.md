# Temporal Sequences

**Phase:** 7  
**Package:** `signverse.sequences`  
**Version:** 0.8.0  
**Schema:** `1.0.0`

## Purpose

Convert ordered **FrameFeatures** into **TemporalSequence** units for later recurrent models.

```text
FrameFeatures[] → SequenceBuilder → TemporalSequence
                                 → SequenceBatch
```

No RNN, training, or inference in this layer.

## CLI

```bash
signverse sequences info
signverse sequences build -o seq.json --synthetic
signverse sequences validate seq.json
signverse sequences inspect
signverse sequences export seq.json -o out.json -f json
```

## Docs

[architecture](architecture.md) · [builder](builder.md) · [padding](padding.md) · [batching](batching.md) · [validation](validation.md)
