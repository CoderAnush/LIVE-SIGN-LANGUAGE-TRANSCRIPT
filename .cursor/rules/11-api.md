# 11 — API Conventions

**Title:** SignVerse REST and WebSocket API Rules  
**Purpose:** Keep public contracts stable, explicit, and versioned.  
**Authority:** [`idea.md`](../../idea.md) §23; REQ-API-*; DDR-009.  

---

## 1. Purpose

Define REST naming, WebSocket event design, errors, OpenAPI, validation, auth, and streaming semantics for agents implementing endpoints.

---

## 2. Responsibilities

- Lock `/v1` conventions.  
- Distinguish partial vs final transcript events.  
- Ensure consistent error envelopes.  

---

## 3. REST conventions

### 3.1 Fundamentals

| Topic | Rule |
|-------|------|
| Prefix | `/v1` for product resources |
| Style | Resource nouns, plural: `/v1/sessions` |
| JSON | UTF-8, `application/json` |
| IDs | UUIDs as strings |
| Time | ISO-8601 UTC |

### 3.2 Target routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Liveness |
| GET | `/ready` | Readiness |
| POST | `/v1/sessions` | Create session |
| GET | `/v1/sessions/{id}` | Metadata |
| POST | `/v1/sessions/{id}/stop` | End |
| GET | `/v1/sessions/{id}/transcript` | Finals |
| GET | `/v1/models` | List packs |
| POST | `/v1/jobs/transcribe` | Offline job |
| POST | `/v1/auth/token` | Auth |

Breaking changes → `/v2` + DDR (`REQ-API-002`).

---

## 4. WebSocket conventions

### Endpoint

`/v1/sessions/{id}/stream`

### Client → server

| Type | Payload |
|------|---------|
| `media.frame` | binary or JSON metadata + bytes |
| `client.control` | `pause` / `resume` / `end` |

### Server → client

| Event | Semantics |
|-------|-----------|
| `session.started` | stream accepted |
| `transcript.partial` | unstable (`REQ-API-001`) |
| `transcript.final` | committed |
| `transcript.correction` | edit |
| `audio.final` | TTS |
| `session.error` | structured error |
| `session.closed` | done |

### Envelope example

```json
{
  "event": "transcript.partial",
  "session_id": "…",
  "sequence": 42,
  "payload": { "text": "hello", "confidence": 0.71 },
  "ts": "2026-08-03T18:00:00Z"
}
```

Heartbeat: server ping / client pong with idle timeout from config.

---

## 5. Naming

| Kind | Style |
|------|-------|
| JSON fields | snake_case |
| Event names | domain.action |
| Error codes | snake_case machine strings |

---

## 6. Error responses

Uniform REST envelope:

```json
{
  "error": {
    "code": "session_not_found",
    "message": "Session not found",
    "request_id": "…"
  }
}
```

| HTTP | When |
|------|------|
| 400 | validation / domain client errors |
| 401 | missing/invalid auth |
| 403 | ownership violation |
| 404 | missing resource |
| 409 | illegal state transition |
| 429 | rate limited |
| 500 | unexpected |

WS errors use `session.error` with the same `code` vocabulary where possible.

---

## 7. OpenAPI

- FastAPI generates OpenAPI from pydantic models.  
- Every route has `summary` and response models.  
- Keep examples up to date in `docs/api/` when added.  

---

## 8. Validation

- Pydantic v2 for all bodies and query params.  
- Enforce max upload/frame size.  
- Reject unknown fields if model configured so for security-sensitive posts.  

---

## 9. Authentication

- Same policy for REST and WS (`REQ-SEC-002`).  
- Bearer JWT when enabled.  
- Anonymous only with explicit config.  

---

## 10. Streaming APIs rules

1. Partials may rewrite freely; clients must not assume permanence.  
2. Finals are append-only except via `correction`.  
3. Server may close WS on policy violation (rate/size).  
4. Sequence numbers increase monotonically per session.  

---

## 11. Best practices

- Version payloads with optional `schema_version` when evolving.  
- Provide contract tests against OpenAPI.  
- Document rate limits in OpenAPI description.  

---

## 12. Examples

**Create session response**

```json
{
  "id": "0f3e…",
  "state": "connecting",
  "privacy_mode": "ephemeral",
  "language_pack_id": "asl_v1",
  "model_version_ids": ["bilstm_attn_ctc@1.2.0"]
}
```

---

## 13. Cross-references

- Backend structure: `09-backend.md`  
- Security: `16-security.md`  
- Frontend consumers: `10-frontend.md`  
- idea.md §23  
