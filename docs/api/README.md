# SignVerse API Documentation

**Status:** Contract direction (documentation only)  
**Authority:** [`idea.md`](../../idea.md) §23; [API Cursor rules](../../.cursor/rules/11-api.md)  
**Implementation note:** Phase 0 exposes health endpoints only. Full `/v1` routes arrive in later phases. This folder defines **normative contracts** so implementation remains consistent.

---

## Contents

| Document | Topic |
|----------|--------|
| [rest.md](rest.md) | REST philosophy, resources, errors, auth, versioning |
| [websocket.md](websocket.md) | Streaming session protocol, events, backpressure |

## Related

- [Documentation index](../index.md)  
- [Architecture](../ARCHITECTURE.md)  
- [Governance](../governance.md)  
- [ADR index](../adr/README.md)  
- Phase reports: [phases/](../phases/)  

---

## API philosophy

1. **Contract-first** — Pydantic/OpenAPI schemas define the surface; clients depend on versioned contracts.  
2. **Streaming-native** — Continuous transcription is a session with partial and final events, not only request/response.  
3. **Thin edge** — HTTP/WS handlers map I/O; domain rules live in application services (`idea.md` Clean Architecture).  
4. **Privacy-aware** — Default ephemeral media; APIs never require video retention.  
5. **Fail clearly** — Stable machine-readable error codes.  

## Current runtime (Phase 0)

| Method | Path | Status |
|--------|------|--------|
| GET | `/health` | Implemented |
| GET | `/ready` | Implemented (models not required) |
| `*` | `/v1/*` | Specified here; implemented in later phases |

---

## Versioning strategy

| Layer | Scheme |
|-------|--------|
| URL | `/v1`, `/v2`, … for breaking HTTP API changes |
| Events | Logical event names; optional `schema_version` on envelopes when evolving |
| Package | Python package semver independent of URL version |

Breaking changes require a new major API prefix and an ADR when contract philosophy shifts (`idea.md` REQ-API-002).

---

## Cross-cutting conventions (summary)

| Topic | Convention |
|-------|------------|
| JSON fields | `snake_case` |
| IDs | UUID strings |
| Times | ISO-8601 UTC |
| Errors | Unified envelope (see [rest.md](rest.md)) |
| Auth | Same policy on REST and WS (see [rest.md](rest.md)) |

Full detail in the child documents.
