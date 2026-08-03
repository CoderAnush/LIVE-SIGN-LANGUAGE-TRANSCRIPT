# WebSocket Streaming Conventions

**Authority:** [`idea.md`](../../idea.md) §§11, 23; [`.cursor/rules/11-api.md`](../../.cursor/rules/11-api.md); [`.cursor/rules/08-inference.md`](../../.cursor/rules/08-inference.md)  
**Scope:** Documentation only — normative for future implementation (primarily Phase 6+).

---

## 1. Philosophy

Continuous transcription is a **session-scoped stream**:

- Client sends media frames (or feature chunks in advanced modes)  
- Server emits **partial** (unstable) and **final** (committed) transcript events  
- Control messages pause/resume/end the session  

REST creates and inspects sessions; WebSocket carries the **data plane**.

---

## 2. Endpoint (target)

```text
WS /v1/sessions/{id}/stream
```

Prerequisites:

1. Session created via `POST /v1/sessions`  
2. Client authenticated per the same policy as REST  
3. Session state allows streaming (`connecting` → `active`)  

---

## 3. Streaming principles

| Principle | Rule |
|-----------|------|
| Partial instability | `transcript.partial` may rewrite freely (`REQ-API-001`) |
| Final commit | `transcript.final` is append-only except via `correction` |
| Backpressure | Bounded queues; drop policy emits metrics and may signal client |
| Sequence numbers | Monotonic per session for event ordering |
| Heartbeats | Config-driven idle timeout and ping/pong |
| Privacy | Frames processed ephemerally by default; no server-side video dump |

---

## 4. Envelope format

All server→client messages use a JSON envelope:

```json
{
  "event": "transcript.partial",
  "session_id": "0f3e9c2a-1111-2222-3333-444455556666",
  "sequence": 42,
  "schema_version": "1",
  "ts": "2026-08-03T18:00:00.123Z",
  "payload": {
    "text": "hello",
    "confidence": 0.71
  }
}
```

| Field | Required | Meaning |
|-------|----------|---------|
| `event` | yes | Event type name |
| `session_id` | yes | Session UUID |
| `sequence` | yes | Monotonic event id |
| `schema_version` | recommended | Envelope schema |
| `ts` | yes | Server UTC timestamp |
| `payload` | yes | Event-specific object |

---

## 5. Event catalog

### Server → client

| Event | Meaning |
|-------|---------|
| `session.started` | Stream accepted; session active |
| `transcript.partial` | Live unstable text |
| `transcript.final` | Committed segment |
| `transcript.correction` | Post-edit of a committed span |
| `audio.final` | Optional TTS payload or URL reference |
| `session.error` | Recoverable or fatal structured error |
| `session.closed` | Cleanup complete |

### Client → server

| Type | Meaning |
|------|---------|
| `media.frame` | Frame bytes + metadata (or binary protocol variant documented at implement time) |
| `client.control` | `pause` / `resume` / `end` |

Binary frame protocols must document framing in the implementing phase report without changing these event names.

---

## 6. Error events

```json
{
  "event": "session.error",
  "session_id": "…",
  "sequence": 99,
  "ts": "…",
  "payload": {
    "code": "frame_too_large",
    "message": "Frame exceeds configured maximum",
    "fatal": false
  }
}
```

`fatal: true` implies the server will close the socket after the error.

Error `code` vocabulary should align with REST where applicable.

---

## 7. Authentication

- Credentials supplied via query token **or** first-message auth **or** header-capable clients as implemented—**one** documented method per phase report  
- Must match REST policy: anonymous only when configured; production requires auth  
- Unauthorized connections close without processing media  

---

## 8. Naming conventions

| Item | Style |
|------|-------|
| Event names | `domain.action` lowercase |
| Payload fields | snake_case |
| Control actions | snake_case verbs |

---

## 9. Streaming lifecycle

```mermaid
sequenceDiagram
  participant C as Client
  participant S as Server
  C->>S: REST POST /v1/sessions
  S-->>C: session id
  C->>S: WS connect /v1/sessions/{id}/stream
  S-->>C: session.started
  loop signing
    C->>S: media.frame
    S-->>C: transcript.partial
  end
  S-->>C: transcript.final
  C->>S: client.control end
  S-->>C: session.closed
```

---

## 10. Related documents

- [REST](rest.md)  
- [API index](README.md)  
- [Inference rules](../../.cursor/rules/08-inference.md)  
- [Performance targets](../quality.md)  
- [idea.md data flow](../../idea.md)  
