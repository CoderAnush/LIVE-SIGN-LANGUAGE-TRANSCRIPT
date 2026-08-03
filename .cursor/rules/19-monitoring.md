# 19 — Monitoring

**Title:** SignVerse Monitoring and Observability Rules  
**Purpose:** Standardize logs, metrics, traces, health, and alerts for operations.  
**Authority:** [`idea.md`](../../idea.md) §§30–31; REQ-OBS-*.  

---

## 1. Purpose

Make sessions and inference diagnosable without ad-hoc SSH debugging.

---

## 2. Responsibilities

- Logging, Prometheus metrics, Grafana, health probes, tracing, alert policy.  

---

## 3. Logging

| Rule | Detail |
|------|--------|
| Format | text or JSON via `logging.json_logs` |
| Correlation | `request_id`, `session_id` always when known |
| Levels | INFO prod default; DEBUG dev |
| Content | lifecycle, drops, model load, auth failures |
| Privacy | no frames, no tokens, minimal PII |

Use package logger factory.

---

## 4. Health checks

| Endpoint | Meaning |
|----------|---------|
| `/health` | process up |
| `/ready` | dependencies + models as required by phase |

Orchestrators (K8s, Compose healthcheck) depend on these. Ready may be false during model load.

---

## 5. Metrics (Prometheus direction)

`REQ-OBS-001`: latency histograms labeled by `model_version` and `stage`.

Core metrics:

| Metric | Type | Labels |
|--------|------|--------|
| `http_request_duration_seconds` | histogram | route, status |
| `ws_active_sessions` | gauge | |
| `inference_stage_duration_seconds` | histogram | stage, model_version |
| `frames_dropped_total` | counter | reason |
| `transcript_events_total` | counter | kind |
| `model_load_success` | gauge/counter | model_version |

Expose `/metrics` when Phase 17 lands (path may be internal-only).

---

## 6. Grafana

- Dashboard JSON under `infrastructure/monitoring/`.  
- Panels: RPS, error rate, P95 latency, GPU, active sessions, drop rate.  

---

## 7. Tracing

- Optional OpenTelemetry later.  
- If enabled, sample rates config-driven.  
- Span stages: accept_frame, perceive, recognize, decode, publish.  

---

## 8. Alerts (examples)

| Alert | Condition |
|-------|-----------|
| API high error rate | 5xx > threshold 5m |
| Ready failing | ready != 200 2m |
| Drop rate spike | drops/session elevated |
| GPU OOM restarts | container restarts |
| Queue depth high | sustained saturation |

Alerts page operators, not users.

---

## 9. Rules

1. New network endpoints publish RED metrics.  
2. Inference stages observe duration.  
3. Dashboards updated when SLOs change.  
4. Runbooks for top alerts in `docs/ops/`.  

---

## 10. Best practices

- Avoid high-cardinality labels (no raw session_id on metrics).  
- Log structured key=value for simple grep and JSON for prod.  
- Correlate MLflow training with production model_version labels.  

---

## 11. Examples

```text
2026-08-03T18:00:00 | INFO | signverse.api | session_started session_id=… model=bilstm_attn_ctc@1.2.0
```

---

## 12. Cross-references

- Performance: `17-performance.md`  
- Deploy probes: `18-deployment.md`  
- idea.md §30  
