# Architecture Decision Records (ADR)

**Project:** SignVerse AI  
**Authority chain:** [`idea.md`](../../idea.md) (supreme) → ADRs in this directory → architecture docs → Cursor rules → code  

---

## Purpose

Architecture Decision Records (ADRs) capture **durable technical decisions**: the context, options considered, the choice made, and the consequences.

SignVerse maintains:

| Record type | Location | Role |
|-------------|----------|------|
| **DDR** (Design Decision Record) | [`idea.md`](../../idea.md) Design Decision Log | Constitution-level locks (binding for agents and roadmap) |
| **ADR** (this folder) | `docs/adr/` | Reviewable decision documents with lifecycle, review history, and implementation-facing rationale |

**Rule:** ADRs must never contradict `idea.md`. If an accepted ADR conflicts with `idea.md`, amend `idea.md` first (DDR) or reject the ADR.

Related reading:

- [Governance](../governance.md)
- [Documentation index](../index.md)
- [Decision process for Cursor agents](../../.cursor/rules/22-decision-log.md)

---

## Numbering convention

| Item | Rule |
|------|------|
| Format | `ADR-NNN-short-kebab-title.md` |
| Sequence | Zero-padded three digits: `ADR-000`, `ADR-001`, … |
| `ADR-000` | Reserved for the template |
| Uniqueness | Never reuse numbers |
| Supersession | New ADR may supersede an old one; both remain in git history |

Examples:

- `ADR-001-project-scope.md`
- `ADR-002-mediapipe-holistic.md`
- `ADR-003-bilstm-roadmap.md`

---

## Status values

| Status | Meaning |
|--------|---------|
| **Proposed** | Draft under discussion; not binding |
| **Accepted** | Approved; implementation must follow |
| **Deprecated** | Still historically true but no longer preferred for new work |
| **Superseded** | Replaced by a newer ADR (link required) |
| **Rejected** | Considered and declined (kept for memory) |

Only **Accepted** ADRs are mandatory for new implementation. **Proposed** ADRs must not drive production defaults.

---

## Lifecycle

```mermaid
flowchart LR
  P[Proposed] --> A[Accepted]
  P --> R[Rejected]
  A --> D[Deprecated]
  A --> S[Superseded]
  D --> S
```

1. Author opens a PR with a **Proposed** ADR using the template.  
2. Reviewers check alignment with `idea.md` and impacts.  
3. On merge of an accepted decision, status becomes **Accepted** and `idea.md` DDR is updated if the decision is constitution-level.  
4. Later changes **Supersede** or **Deprecate** rather than rewriting history silently.

---

## How to create a new ADR

1. Copy [`ADR-000-template.md`](ADR-000-template.md) to `ADR-NNN-short-title.md` with the next free number.  
2. Fill all required sections; no placeholders.  
3. Set status **Proposed**.  
4. Open PR referencing affected phases and Cursor rules.  
5. If accepted and architecture-binding:  
   - Update `idea.md` DDR log  
   - Update [docs/ARCHITECTURE.md](../ARCHITECTURE.md) if topology changes  
   - Update relevant [`.cursor/rules`](../../.cursor/rules/) if agent behavior changes  
6. Change status to **Accepted** in the same PR when approved.  
7. Link the ADR from [docs/index.md](../index.md) and this README table.

---

## Current ADRs

| ID | Title | Status |
|----|-------|--------|
| [ADR-000](ADR-000-template.md) | Template | N/A |
| [ADR-001](ADR-001-project-scope.md) | Continuous sign language product scope | Accepted |
| [ADR-002](ADR-002-mediapipe-holistic.md) | MediaPipe Holistic perception | Accepted |
| [ADR-003](ADR-003-bilstm-roadmap.md) | RNN → Bi-LSTM → Attention → CTC model path | Accepted |

---

## Review standards

- Alternatives must be real, not straw men.  
- Consequences must include costs and constraints.  
- References must cite `idea.md` sections and DDRs where applicable.  
- No silent expansion of v1 scope (see [Version 1.0 freeze](../ARCHITECTURE.md#version-10-architecture-freeze)).  
