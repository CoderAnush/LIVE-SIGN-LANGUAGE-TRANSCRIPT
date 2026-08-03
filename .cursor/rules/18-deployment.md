# 18 — Deployment

**Title:** SignVerse Deployment Rules  
**Purpose:** Standardize Docker, Compose, Kubernetes, NGINX, environments, and production rollout.  
**Authority:** [`idea.md`](../../idea.md) §28; REQ-DEP-*; DDR-001 monorepo deliverables.  

---

## 1. Purpose

Make SignVerse shippable beyond a developer laptop with predictable topology and secrets.

---

## 2. Responsibilities

- Containerization, orchestration, edge proxy, env configs, cloud notes.  

---

## 3. Docker

| Rule | Detail |
|------|--------|
| Base images | pin major; prefer slim official Python/Node |
| Multi-stage | build frontend artifacts; slim runtime |
| Non-root | run as non-root when feasible |
| .dockerignore | exclude data/models/artifacts/venv |
| One concern | separate tags: `api`, `worker`, `web` optional |

Dockerfile exists at repo root for API baseline (Phase 0). Expand carefully without stuffing training GPUs into API image unless intentional.

---

## 4. Docker Compose

| File | Use |
|------|-----|
| `docker-compose.yml` | local baseline |
| `docker-compose.prod.yml` | hardened prod-like |
| overrides | local untracked |

`REQ-DEP-001`: `docker compose up --build` brings API (web as phases progress).

Include postgres/redis when Phase 15+ services require them.

---

## 5. Kubernetes

Target objects under `infrastructure/k8s/`:

- Deployments: api, worker, web  
- Services  
- Ingress  
- ConfigMaps / Secrets  
- HPA (CPU/custom metrics)  
- optional GPU device plugin notes for inference pools  

Rules:

- No secrets baked in images.  
- Readiness/liveness probes on `/ready` and `/health`.  
- Resource requests/limits required.  

---

## 6. NGINX

| Role | Config |
|------|--------|
| TLS termination | certificates via secret/volume |
| Reverse proxy | `/api` → api service; `/` → web |
| WS upgrade | headers for WebSocket |
| Limits | body size, timeouts aligned with long sessions |

Configs live under `infrastructure/nginx/`.

---

## 7. Environment configs

| Env | Traits |
|-----|--------|
| development | anonymous may be on; DEBUG logs |
| staging | prod-like secrets; smaller replicas |
| production | anonymous off; JSON logs; TLS; stricter CORS |

Mode overlays: `configs/modes/*.yaml` + env vars.

---

## 8. Cloud deployment

Cloud-agnostic manifests preferred. When using a specific cloud:

- document GPU node pools  
- object storage for artifacts  
- managed Postgres/Redis acceptable  
- external MLflow optional  

Do not hardcode cloud account IDs in code.

---

## 9. Production deployment process

1. Build & tag images `signverse-api:<semver>`.  
2. Migrate DB.  
3. Deploy canary/staging.  
4. Soak health/metrics.  
5. Promote production.  
6. Keep rollback image.  

---

## 10. Rules

1. Immutable tags for releases (no floating `latest` as sole prod pin).  
2. Config checksum / version annotated on deploy.  
3. Train images separate from serve when CUDA stacks diverge.  
4. Document port maps in deploy docs.  

---

## 11. Best practices

- SBOM later optional.  
- Network policies between api and DB.  
- Horizontal pods for api; dedicated GPU deploy for inference if split.  

---

## 12. Examples

```yaml
# probe sketch
livenessProbe:
  httpGet: { path: /health, port: 8000 }
readinessProbe:
  httpGet: { path: /ready, port: 8000 }
```

---

## 13. Cross-references

- Monitoring: `19-monitoring.md`  
- Security: `16-security.md`  
- Phase 18: `idea.md` Phase 18  
