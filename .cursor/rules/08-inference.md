# 08 — Inference

**Title:** SignVerse Real-Time Inference Rules  
**Purpose:** Constrain live and batch inference stacks, runtimes, and latency discipline.  
**Authority:** [`idea.md`](../../idea.md) §§11, 12, 20, 34; DDR-013; REQ-PERF-*.  

---

## 1. Purpose

Ensure inference is port-driven, streaming-safe, optimizable via ONNX/TensorRT, and measurable against latency targets.

---

## 2. Responsibilities

- Define realtime webcam pipeline stages.  
- Specify Torch/ONNX/TensorRT selection.  
- Separate streaming vs batch paths.  

---

## 3. Real-time inference pipeline

```mermaid
flowchart TD
  CAM[Webcam frames] --> VAL[Validate size FPS]
  VAL --> Q[Bounded session queue]
  Q --> PER[Holistic features]
  PER --> BUF[Feature ring buffer]
  BUF --> WIN[Build window]
  WIN --> RT[Runtime forward]
  RT --> CTC[CTC decode]
  CTC --> LM[Language optional]
  LM --> EVT[partial or final events]
```

**Rules:**

- Drop frames under backpressure; emit metrics (`drop_rate`).  
- Partial emit interval from config (`realtime.partial_emit_interval_ms`).  
- Finals via endpointing policy (idle/motion thresholds).  
- Never block capture thread on network TTS.  

---

## 4. Runtime backends

| Backend | Role |
|---------|------|
| `torch` | reference correctness |
| `onnx` | portable production default candidate |
| `tensorrt` | NVIDIA optimized SKU |

Selection via config `inference.runtime`. Implement behind `IContinuousRecognizer` / runtime ports.

Parity tests between torch and ONNX required (tolerance documented).

---

## 5. ONNX

- Export script: `signverse export-onnx` / `scripts/export_onnx.py`.  
- Opset version pinned in config.  
- Dynamic axes for time dimension when needed.  
- Validate with fixed toy tensors in CI.  

---

## 6. TensorRT

- Optional build from ONNX for GPU deploys.  
- Engines are hardware-specific; store as artifacts with device tag.  
- Fail soft: if TRT unavailable, fall back to ONNX/Torch with log.  

---

## 7. Webcam pipeline

| Step | Requirement |
|------|-------------|
| Capture | OpenCV or browser media then WS |
| Color space | Document RGB/BGR conversion once |
| Resolution | Cap via config; downscale before Holistic if needed |
| Timestamps | Monotonic ms stamps on `FramePacket` |
| Privacy | Ephemeral: free frame buffers after features |

---

## 8. Streaming inference

- Session-scoped model handles or shared model with thread-safe forward.  
- Prefer one GPU worker pool over per-socket model load.  
- Sequence window strategies: rolling or growing-from-last-final (`idea.md` §19).  

WS events: see `11-api.md`.

---

## 9. Batch inference

Worker path:

1. Load video file  
2. Offline extract features  
3. Full-sequence or chunked decode  
4. Write transcript artifact  

Share code with online through application services, not copy.

---

## 10. Latency targets (reference GPU)

| Metric | Target |
|--------|--------|
| Partial P50 | ≤ 500 ms |
| Partial P95 | ≤ 900 ms |
| Final P95 after idle | ≤ 1500 ms |
| Capture FPS | 15–30 sustained |

CPU-only may miss SLOs; document tier. Details: `17-performance.md`, `idea.md` §34.

---

## 11. Rules

1. No naked global `model = load()` without lifecycle.  
2. Feature schema checked at model load.  
3. Warmup allowed on process start for GPU.  
4. Record `forward_ms`, `decode_ms`, `perception_ms`.  
5. Batch path must not require a browser.  

---

## 12. Best practices

- Profile stage timings before optimizing models.  
- Prefer reducing window cost and perception cost before exotic kernels.  
- Keep beam width small for live paths.  

---

## 13. Examples

```yaml
inference:
  runtime: onnx
  device: cuda:0
  max_window_frames: 128
  stride_frames: 4
  beam_width: 1
realtime:
  max_frame_queue: 64
  partial_emit_interval_ms: 200
```

---

## 14. Cross-references

- Backend orchestration: `09-backend.md`  
- Features: `06-feature-engineering.md`  
- Deploy: `18-deployment.md`  
- Monitoring: `19-monitoring.md`  
