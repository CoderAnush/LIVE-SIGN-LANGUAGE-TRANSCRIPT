# 09 — Backend

**Title:** SignVerse Backend (FastAPI) Standards  
**Purpose:** Define server structure for `apps/api` and presentation/application backend services.  
**Authority:** [`idea.md`](../../idea.md) §§23, 25; DDR-009.  

---

## 1. Purpose

Keep the backend modular, injectable, observable, and thin at the HTTP edge.

---

## 2. Responsibilities

- FastAPI app layout, DI, routers, services, repositories, middleware, auth, caching conventions.  

---

## 3. FastAPI standards

| Item | Rule |
|------|------|
| Entry | `apps/api/main.py` creates app via factory when mature |
| Version | Routes under `/v1` for product APIs |
| Docs | OpenAPI auto; keep descriptions accurate |
| Async | Prefer async endpoints for I/O; offload CPU via threadpool as needed |
| Settings | Inject `SignVerseSettings` / config manager |

```python
def create_app() -> FastAPI:
    app = FastAPI(title="SignVerse AI", version=__version__)
    app.include_router(sessions.router, prefix="/v1")
    return app
```

---

## 4. Dependency injection

- Use `fastapi.Depends` for request-scoped resources.  
- App state holds long-lived resources (model runtime, redis pools).  
- Composition root wires ports to adapters at startup.  

```python
def get_session_orchestrator(request: Request) -> SessionOrchestrator:
    return request.app.state.session_orchestrator
```

Avoid importing infrastructure types inside routers beyond Depends providers.

---

## 5. Routers

| Router module | Owns |
|---------------|------|
| health | `/health`, `/ready` |
| sessions | session CRUD + stop |
| models | model list |
| auth | token issue (phase 15+) |
| jobs | offline jobs |

Routers: validate → call service → map errors → return schema.

No business rules beyond mapping.

---

## 6. Services

Application services (`SessionOrchestrator`, `StreamCoordinator`, …) implement use cases.  
They depend only on ports.

---

## 7. Repositories

| Implementation | Phase | Notes |
|----------------|-------|-------|
| In-memory | 5+ early | tests and dev |
| Postgres | 15+ | system of record |
| Redis side cache | 15+ | hot partials |

Interface: `ISessionRepository` already defined in ports.

---

## 8. Middleware

Recommended chain:

1. Request ID generation  
2. Structured access logging  
3. CORS (config origins)  
4. Auth (when enabled)  
5. Exception handlers for `SignVerseError`  

Do not log bodies containing media.

---

## 9. Logging

- Bind `request_id` and `session_id`.  
- Log session lifecycle and backpressure.  
- Use same package logger factory as CLI.  

---

## 10. Authentication

See `16-security.md` and `idea.md` §27.

| Mode | When |
|------|------|
| Anonymous allowed | only if `auth.allow_anonymous: true` (dev) |
| JWT access | Phase 15+ production path |
| Production | anonymous disabled |

---

## 11. Caching

| Cache | Use |
|-------|-----|
| Redis | session hot state, rate limits, pubsub |
| Process memory | model weights, immutable vocab |
| HTTP cache | mostly disabled for session APIs |

Never cache unauthorized transcript content for other users.

---

## 12. Rules

1. Thin routers.  
2. Ports in constructors.  
3. Typed response models.  
4. Map domain errors to stable HTTP codes.  
5. Ready check reflects model load state after serving phases.  

---

## 13. Best practices

- Startup: load config, configure logging, connect pools, warm model.  
- Shutdown: close WS, drain queues with timeout.  
- Prefer pydantic models for all JSON bodies.  

---

## 14. Examples

**Error mapping**

```python
@app.exception_handler(SignVerseError)
async def signverse_error_handler(request: Request, exc: SignVerseError):
    return JSONResponse(
        status_code=400,
        content={"error": {"code": exc.code, "message": exc.message}},
    )
```

---

## 15. Cross-references

- API contracts: `11-api.md`  
- DB: `12-database.md`  
- Inference streaming: `08-inference.md`  
- Architecture: `02-architecture.md`  
