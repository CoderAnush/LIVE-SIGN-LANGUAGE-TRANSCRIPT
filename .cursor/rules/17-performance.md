# 17 — Performance

**Title:** SignVerse Performance Rules  
**Purpose:** Encode latency, FPS, memory, GPU, profiling, and optimization rules for continuous realtime inference.  
**Authority:** [`idea.md`](../../idea.md) §§6, 34–35; REQ-NFR-PERF, REQ-PERF-001.  

---

## 1. Purpose

Keep SignVerse interactive under load and prevent “accidental” O(n) work on hot paths.

---

## 2. Responsibilities

- Define numeric targets, measurement method, and optimization order.  

---

## 3. Latency targets (reference GPU tier)

| Metric | Target |
|--------|--------|
| Partial transcript P50 | ≤ 500 ms capture→event |
| Partial P95 | ≤ 900 ms |
| Final P95 after idle threshold | ≤ 1500 ms |
| WS event serialization | negligible vs model |

CPU-only tier: functional completeness > meeting Ref GPU SLOs.

---

## 4. FPS targets

| Stage | Target |
|-------|--------|
| Capture admission | 15–30 FPS sustained under cap |
| Perception | match capture or intentionally subsample with config |
| Recognition stride | config `stride_frames` balances quality/latency |

Do not silently drop below documented rates without metrics.

---

## 5. Memory targets

| Concern | Policy |
|---------|--------|
| Frame queue | hard cap `max_frame_queue` |
| Feature buffer | bounded ring |
| GPU | one model load per worker; no per-session full copy if avoidable |
| Host RAM | free frames after feature extract in ephemeral mode |

Leak rule: every session close releases queues and WS buffers.

---

## 6. GPU usage

- Prefer dedicated inference workers when multi-session.  
- Batch only when latency allows (often batch=1 live).  
- Warmup on startup.  
- Monitor utilization and XID/OOM errors.  

---

## 7. Profiling

| Tooling direction | Use |
|-------------------|-----|
| Stage timers | perception/forward/decode ms histograms |
| `cProfile` / py-spy | rare CPU hotspots |
| Nsight / torch profiler | model kernels |
| Browser performance | UI jank |

Profile before micro-optimizing Python loops after MediaPipe.

---

## 8. Optimization rules (order of attack)

1. Measure stage costs.  
2. Reduce resolution / window / stride carefully.  
3. Cache static vocab/tensors.  
4. ONNX/TRT export.  
5. Algorithmic beam/LM cost cut for live path.  
6. Only then low-level kernel tricks.  

**Forbidden:** optimizing by removing safety checks or disabling auth.

---

## 9. Rules

1. Performance claims need JSON benchmarks (`REQ-PERF-001`).  
2. Backpressure over unbounded queues.  
3. Partials rate-limited by config interval.  
4. Heavy LM may skip partials and run on finals only.  
5. Tests must not require gold-tier GPU for unit suite.  

---

## 10. Best practices

- Separate interactive config profile vs offline accuracy profile.  
- Record p50/p95, not only means.  
- Include cold-start vs steady-state figures.  

---

## 11. Examples

```yaml
realtime:
  max_frame_queue: 64
  partial_emit_interval_ms: 200
inference:
  max_window_frames: 128
  stride_frames: 4
  beam_width: 1
  lm_on_partials: false
```

---

## 12. Cross-references

- Inference: `08-inference.md`  
- Monitoring: `19-monitoring.md`  
- Scalability: `idea.md` §35  
