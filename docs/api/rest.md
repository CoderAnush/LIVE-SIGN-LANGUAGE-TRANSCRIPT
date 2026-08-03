# REST API Conventions

**Authority:** [`idea.md`](../../idea.md) §23; [`.cursor/rules/11-api.md`](../../.cursor/rules/11-api.md)  
**Scope:** Documentation only — normative for future implementation.

---

## 1. Philosophy

REST manages **control-plane** resources: sessions, models, jobs, auth, and transcript fetch. High-frequency frames and live partials flow over WebSocket ([websocket.md](websocket.md)).

Principles:

- Resource-oriented URLs under `/v1`  
- Explicit JSON request/response models  
- Idempotent GETs; POST for creation and commands  
- OpenAPI generated from FastAPI when implemented  

---

## 2. Versioning

| Rule | Detail |
|------|--------|
| Prefix | Product routes live under `/v1` |
| Compatibility | Additive optional fields allowed within `/v1` if clients ignore unknowns |
| Breaking change | New `/v2` prefix + migration notes + ADR if philosophy changes |
| Health | `/health` and `/ready` remain unversioned operational endpoints |

---

## 3. Naming conventions

| Kind | Style | Example |
|------|-------|---------|
| Paths | plural nouns | `/v1/sessions` |
| Path params | `{id}` | `/v1/sessions/{id}` |
| JSON fields | snake_case | `privacy_mode`, `language_pack_id` |
| Enums | snake_case strings | `connecting`, `ephemeral` |
| Error codes | snake_case | `session_not_found` |

---

## 4. Response format

Successful resource responses return domain JSON objects (or lists) without a mandatory generic wrapper.

**Example — create session (target):**

```json
{
  "id": "0f3e9c2a-1111-2222-3333-444455556666",
  "state": "connecting",
  "privacy_mode": "ephemeral",
  "language_pack_id": "asl_v1",
  "model_version_ids": ["bilstm_attn_ctc@1.0.0"],
  "created_at": "2026-08-03T18:00:00Z"
}
```

List endpoints return:

```json
{
  "items": [ ... ],
  "next_cursor": null
}
```

when pagination is introduced.

---

## 5. Error format

All REST errors use a single envelope:

```json
{
  "error": {
    "code": "session_not_found",
    "message": "Session not found",
    "request_id": "req_01HZX…"
  }
}
```

| HTTP | Typical use |
|------|-------------|
| 400 | Validation or domain client error |
| 401 | Missing/invalid authentication |
| 403 | Authenticated but not authorized |
| 404 | Unknown resource |
| 409 | Illegal state transition |
| 429 | Rate limited |
| 500 | Unexpected server failure |

`code` is stable for client branching; `message` is human-readable and may change.

---

## 6. Authentication approach

| Environment | Policy |
|-------------|--------|
| Development | `auth.allow_anonymous` may be true |
| Production | Anonymous **disabled**; Bearer JWT (Phase 15+) |

Rules (from constitution / security rules):

- Same authZ for session ownership on all session resources  
- Tokens never logged  
- WebSocket uses the same credential policy as REST  

Detailed security engineering: [`.cursor/rules/16-security.md`](../../.cursor/rules/16-security.md).

---

## 7. Target resource map (not all implemented yet)

| Method | Path | Purpose | Phase |
|--------|------|---------|-------|
| GET | `/health` | Liveness | 0 |
| GET | `/ready` | Readiness | 0 |
| POST | `/v1/sessions` | Create session | 6 |
| GET | `/v1/sessions/{id}` | Session metadata | 6 |
| POST | `/v1/sessions/{id}/stop` | End session | 6 |
| GET | `/v1/sessions/{id}/transcript` | Committed transcript | 6 |
| GET | `/v1/models` | List model packs | 6+ |
| POST | `/v1/jobs/transcribe` | Offline job | 6/worker |
| POST | `/v1/auth/token` | Issue token | 15 |

---

## 8. Validation

- All bodies validated with Pydantic v2  
- Hard limits: max payload size, max session duration (config)  
- Reject malformed UUIDs with 400  

---

## 9. Related documents

- [API index](README.md)  
- [WebSocket](websocket.md)  
- [idea.md §23](../../idea.md)  
- [Backend rules](../../.cursor/rules/09-backend.md)  
