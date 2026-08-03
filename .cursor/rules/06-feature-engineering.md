# 06 — Feature Engineering

**Title:** SignVerse Feature Engineering Rules  
**Purpose:** Specify how video becomes model-ready continuous feature sequences.  
**Authority:** [`idea.md`](../../idea.md) §16; REQ-FEAT-*; DDR-005 MediaPipe Holistic.  

---

## 1. Purpose

Define landmark extraction, normalization, derivatives, temporal handling, and storage so train and serve stay in parity.

---

## 2. Responsibilities

- Constrain MediaPipe Holistic usage.  
- Define relative coordinates, angles, distances, velocity, acceleration.  
- Specify feature schema versioning and storage.  

---

## 3. Perception stack

| Stage | Tech |
|-------|------|
| Decode/resize | OpenCV |
| Landmarks | MediaPipe Holistic (pose, left hand, right hand, face) |
| Vectorize/normalize | Pure NumPy functions |
| Window | Sequencing module |

Online and offline extractors **must share** pure transforms (`REQ-FEAT-004`).

---

## 4. Landmarks

### Channels

| Channel | Content | Role |
|---------|---------|------|
| Pose | Body landmarks | Signing space, torso |
| Left hand | 21 points | Manual signals |
| Right hand | 21 points | Manual signals |
| Face | Selected face landmarks | Non-manual markers |

### Raw representation

Prefer Cartesian coordinates plus visibility/presence when available. Reject NaN propagation: convert missing to zeros **and** set validity mask bits (`REQ-FEAT-002`).

---

## 5. Relative coordinates (mandatory)

`REQ-FEAT-001`: Normalize to a body-centric frame.

**Recommended procedure:**

1. Estimate origin as midpoint between shoulders (or documented proxy).  
2. Estimate scale as shoulder width (or torso length fallback).  
3. Transform all landmarks: `(p - origin) / scale`.  
4. Optionally mirror for augmentation only during training.  

Document the exact geometric definition in `feature_schema_version` notes.

---

## 6. Angles and distances

Optional engineered channels (config-toggle):

| Feature | Example |
|---------|---------|
| Pairwise hand-joint distances | thumb–index span |
| Bone angles | angular articulation proxies |
| Inter-hand distance | spatial relation of two hands |
| Hand–face distance | non-manual coupling |

Rules:

- Define index maps once; never hardcode magic landmark indices in multiple files.  
- Keep dimension math unit-tested.  

---

## 7. Velocity and acceleration

Config keys such as `features.use_velocity`, `features.use_acceleration`.

| Order | Formula (per dimension) |
|-------|-------------------------|
| Velocity Δ | `x_t - x_{t-1}` |
| Acceleration ΔΔ | `Δ_t - Δ_{t-1}` |

Rules:

- First frame velocity/accel = 0 or use forward difference scheme documented in schema.  
- Concatenate derivatives after base coordinates when enabled (`REQ-FEAT-003` experimentation policy).  

---

## 8. Temporal normalization

| Concern | Policy |
|---------|--------|
| FPS | Configure target FPS for offline processing |
| Resampling | Deterministic interpolate/skip policy |
| Smoothing | Optional EMA/OneEuro on landmarks with config |
| Windowing | Streaming windows separate from feature extract |

Do not mix random temporal jitter into production inference.

---

## 9. Feature schema

Every model and dataset references `feature_schema_version`.

Minimum schema fields:

```yaml
feature_schema_version: "1.0.0"
channels: [pose, left_hand, right_hand, face]
normalize: shoulder_mid_origin_shoulder_width
include_velocity: false
include_acceleration: false
include_angles: false
feat_dim: 258   # example only; real value computed and documented
mask_policy: zero_with_validity_flags
```

Inference **must refuse** mismatched schemas.

---

## 10. Feature storage

| Mode | Storage |
|------|---------|
| Online | in-memory ring buffer per session |
| Offline | `data/processed/{dataset}/{split}/{id}.npy` or memmap shards |
| Meta | lengths, fps, checksum in sidecar JSON or DB index |

Do not store full video by default (privacy). Features may be retained when dataset policy allows under research processing—not session ephemeral mode.

---

## 11. Rules

1. MediaPipe adapter lives under infrastructure; math stays pure.  
2. No silent dimension changes.  
3. Validity masks required for missing hands.  
4. Train/serve parity of transforms is mandatory.  
5. Augmentations (noise, warp, mirror) train-only.  

---

## 12. Best practices

- Visualize landmarks offline during Phase 3 for QC.  
- Benchmark extract_ms and record in metrics (`stage=perception`).  
- Keep face landmark subsets minimal until ablations justify cost.  

---

## 13. Examples

**Pure normalize sketch**

```python
def normalize_landmarks(
    points: np.ndarray, origin: np.ndarray, scale: float
) -> np.ndarray:
    if scale <= 1e-6:
        scale = 1.0
    return (points - origin) / scale
```

**Bad practice**

```python
# scaling by original pixel width of random webcam frames without body scale
features = landmarks / 640.0
```

---

## 14. Cross-references

- Perception phase: `idea.md` Phase 3  
- Sequences: `idea.md` §19  
- DL input shapes: `04-deep-learning.md`  
- Inference latency: `17-performance.md`  
