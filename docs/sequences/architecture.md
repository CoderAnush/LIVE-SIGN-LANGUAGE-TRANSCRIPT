# Sequence Architecture

```text
FrameFeatures stream (FrameSequence)
      │
      ▼
 SequenceBuilder (fixed / sliding / variable windows)
      │
      ├── padding + masks
      ├── SequenceSampler
      ├── SequenceBatcher → SequenceBatch
      ├── SequenceValidator
      └── SequenceExporter
```

Owns **all** temporal ops. Future ML phases consume `TemporalSequence` only.
