# Changelog

All notable changes to SignVerse AI are documented in this file.

## [0.9.0] — 2026-08-04

### Added

- Phase 8 baseline RNN training platform: `signverse.models`
  - Vanilla RNN classifier over `TemporalSequence` (no Bi-LSTM/Attention/CTC)
  - Trainer, evaluator, predictor, checkpoints, metrics, callbacks, early stopping
  - Optimizers (Adam/AdamW/SGD/RMSProp), schedulers, losses, exporters
  - Pure-Python training backend for CI; optional PyTorch via `signverse[ml]`
  - Config `configs/models/baseline_rnn.yaml`
  - CLI: `signverse {train,evaluate,predict,export,model-info}`
  - Docs: `docs/models/`, `docs/phases/phase-8.md`

### Notes

- Benchmarking baseline only — future architectures must beat these metrics.
- Torch backend activates automatically when PyTorch is installed (`backend: auto`).

## [0.8.0] — 2026-08-04

### Added

- Phase 7 temporal sequence engine: `signverse.sequences`
  - `SequenceBuilder` / `SequencePipeline` / `SequenceRegistry`: `FrameFeatures` → `TemporalSequence`
  - Fixed / sliding / variable windows, stride, sequence IDs
  - Padding, padding/attention/sequence masks, batching, sampling
  - Validator, cache, exporter (JSON/NumPy; Parquet stub)
  - Config `configs/sequences/default.yaml`
  - CLI: `signverse sequences {info,build,validate,inspect,export}`
  - Docs: `docs/sequences/`, `docs/phases/phase-7.md`

### Notes

- Temporal assembly only — no RNN/LSTM/Attention/CTC or training.
- Future ML phases must consume `TemporalSequence` rather than re-windowing features.

## [0.7.0] — 2026-08-04

### Added

- Phase 6 feature engineering: `signverse.features`
  - `FeatureEngine` / `FeaturePipeline` / `FeatureRegistry`: `SkeletonGeometry` → `FrameFeatures`
  - Extractors (hand/pose/face/body/orientation) + symmetry/relative/confidence
  - Normalization (none/minmax/zscore/scale/length), encoding helpers, selectors
  - Validator, cache, exporter (JSON/CSV/NumPy; Parquet stub)
  - Config `configs/features/default.yaml`
  - CLI: `signverse features {info,compute,validate,export,inspect}`
  - Docs: `docs/features/`, `docs/phases/phase-6.md`

### Notes

- Static frame features only — no temporal windows or sequence assembly.
- Downstream ML phases must consume `FrameFeatures` rather than re-deriving features.

## [0.6.0] — 2026-08-04

### Added

- Phase 5 skeletal geometry engine: `signverse.geometry`
  - `GeometryEngine` / `GeometryRegistry`: `HolisticLandmarks` → `SkeletonGeometry`
  - Calculators: angles, vectors, distances, orientation, handedness, symmetry, static relatives
  - Normalization (scale / translation), statistics, validator, cache, exporter (JSON/CSV; Parquet stub)
  - Config `configs/geometry/default.yaml`
  - CLI: `signverse geometry {info,compute,validate,export,inspect}`
  - Docs: `docs/geometry/`, phase report `docs/phases/phase-5.md`

### Notes

- Geometry owns all skeletal mathematics for downstream phases.
- No ML feature vectors, temporal velocity, sequences, or training.

## [0.5.0] — 2026-08-04

### Added

- Phase 4 perception layer: `signverse.perception` package
  - Canonical landmark models (`HolisticLandmarks`, hands/pose/face, extraction results)
  - Isolated MediaPipe Holistic/Hands/Pose/Face adapters + synthetic engine
  - `LandmarkExtractor`, `FrameExtractor`, `BatchExtractor`
  - `PerceptionRegistry`, YAML config (`configs/perception/default.yaml`), cache, validator, exporter
  - CLI: `signverse perception {info,extract,validate,export,inspect}`
  - Documentation under `docs/perception/`
  - Phase completion report `docs/phases/phase-4.md`
  - Optional extra: `pip install 'signverse[perception]'`

### Notes

- Future phases must consume canonical landmarks only; never call MediaPipe directly.
- No feature engineering, sequences, angles, velocities, tensors, or training in this release.

## [0.4.0] — 2026-08-04

### Added

- Phase 3 video infrastructure: `signverse.video` package
  - Canonical models (`VideoFile`, `VideoMetadata`, `FrameInfo`, index, validation reports, cache entries)
  - `VideoReader`, `FrameIterator`, `FrameSampler`, `VideoStream`
  - `VideoRegistry`, `VideoDiscovery`, `VideoLoader`, `VideoValidator`, `VideoCache`, indexing
  - Pluggable backends: file probe, synthetic (tests), optional PyAV (`signverse[video]`)
  - Transform interfaces only (`Transform`, `compose`, `IdentityTransform`)
  - CLI: `signverse video {list,info,validate,metadata,inspect,sample}`
  - Documentation under `docs/video/`
  - Phase completion report `docs/phases/phase-3.md`

### Notes

- Future phases must open videos through `VideoRegistry` / `VideoReader` only.
- No MediaPipe, OpenCV image processing, feature engineering, or training in this release.

## [0.3.0] — 2026-08-03

### Added

- Phase 2 annotation abstraction: `signverse.annotations` package
  - Canonical models (`VideoAnnotation`, gloss/sentence/frame, metadata, provenance)
  - Adapters: WLASL, PHOENIX-2014T, INCLUDE, AUTSL, LSA-T
  - Format parsers (JSON / CSV / TXT / XML)
  - `AnnotationRegistry`, `AnnotationValidator`, `AnnotationExporter` (JSON/CSV; Parquet stub)
  - CLI: `signverse annotations {list,info,validate,convert,export}`
  - Documentation under `docs/annotations/`
  - Phase completion report `docs/phases/phase-2.md`

### Notes

- Future phases must consume canonical annotation objects only.
- No MediaPipe, landmark extraction, training, or preprocessing in this release.

## [0.2.0] — 2026-08-03

### Added

- Phase 1 dataset foundation: `signverse.data` package
  - `DatasetRegistry`, `DatasetValidator`, `DatasetDownloadManager`, `LicenseManager`, `DatasetDiscovery`
  - Manifest and video metadata schemas (Pydantic)
  - Dataset YAML configs: WLASL, PHOENIX-2014T, INCLUDE, LSA-T, AUTSL
  - `data/` tree with documented raw/interim/processed/metadata/manifests/cache/downloads/external layouts
  - CLI: `signverse datasets {list,info,validate,manifest,status,download}`
  - Documentation under `docs/datasets/`
  - Phase completion report `docs/phases/phase-1.md`

### Notes

- Downloads are never automatic; download is framework-only and explicit.
- No MediaPipe, landmark extraction, training, or preprocessing in this release.

## [0.1.0] — 2026-08-03

### Added

- Phase 0 repository foundation (package layout, config, CLI, API health, CI, idea.md, governance docs)
