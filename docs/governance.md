# Repository Governance

**Project:** SignVerse AI  
**Version:** 1.0  
**Status:** Binding process document  
**Last updated:** 2026-08-03  

---

## 1. Purpose

This document defines **how decisions and documents are authorized** at SignVerse. Implementation quality without governance produces architectural drift. Governance without `idea.md` produces process theater.

**Supreme authority:** [`idea.md`](../idea.md).

---

## 2. Authority chain

```text
idea.md  (engineering constitution — highest authority)
    ↓
ADR  (docs/adr — reviewable architecture decisions)
    ↓
Architecture & roadmap docs  (docs/ARCHITECTURE.md, docs/ROADMAP.md, idea phase sections)
    ↓
Cursor knowledge base  (.cursor/SKILLS.md + .cursor/rules/*)
    ↓
Implementation  (src/, apps/, configs/, tests/)
```

| Layer | May contradict higher layer? |
|-------|------------------------------|
| ADR | **No** — must amend `idea.md` first if needed |
| Architecture docs | **No** |
| Cursor rules | **No** — operationalize higher layers |
| Code | **No** — implements Accepted decisions |

If two documents conflict, **prefer the higher layer**. Fix the lower layer in the same change set.

### DDR vs ADR

| Type | Where | Role |
|------|-------|------|
| DDR | `idea.md` Design Decision Log | Constitution locks |
| ADR | `docs/adr/` | Lifecycle-managed decision narratives + review history |

Constitution-level decisions appear in **both** when accepted: DDR for agents scanning `idea.md`, ADR for human review process ([ADR README](adr/README.md)).

---

## 3. Roles (decision ownership)

| Role | Owns |
|------|------|
| **Chief Architect / constitution owner** | `idea.md` amendments, Version freezes |
| **ADR authors** | Proposed decisions in PRs |
| **Phase implementers** | Phase code + `docs/phases/phase-N.md` |
| **Research leads** | `research/` artifacts; promotion only via ADR |
| **Release owner** | Tags, changelog, Phase 19 gates |
| **Cursor agents** | Execute phases under this chain; no silent architecture invention |

Individuals may hold multiple roles in a small team; accountability still maps to artifacts.

---

## 4. Approval workflow

### 4.1 Ordinary phase work

1. Read phase ritual documents ([phase rules](../.cursor/rules/20-phase-rules.md)).  
2. Implement within phase exit criteria.  
3. Pass CI and Definition of Done.  
4. File phase report.  
5. Merge PR.  

No ADR required when no architecture choice is new.

### 4.2 Architecture-affecting change

1. Draft **Proposed** ADR from [template](adr/ADR-000-template.md).  
2. Check conflict with `idea.md` freezes (especially Version 1.0 model path).  
3. If constitution-level: draft DDR amendment text for `idea.md`.  
4. Review (human and/or multi-agent).  
5. Accept → update status, merge ADR + `idea.md` + rules if needed.  
6. Only then implement code that depends on the decision.  

### 4.3 Emergency hotfix

Security or production break-glass fixes may land with:

- minimal documentation debt note in the PR  
- follow-up ADR within one week if architecture was involved  

Do not skip secret-safety rules under emergency label.

---

## 5. Architecture change process

```mermaid
flowchart TD
  N[Need change] --> C{Conflicts with idea.md freeze?}
  C -->|Yes| A[Amend idea.md DDR + Version notes]
  C -->|No| B[ADR Proposed]
  A --> B
  B --> R[Review]
  R --> X{Accept?}
  X -->|No| J[Rejected ADR kept]
  X -->|Yes| U[Accepted ADR + docs + rules]
  U --> I[Implementation + tests]
  I --> P[Phase report / changelog]
```

**Version 1.0 special rule:** Transformer-based **production encoder replacement** is frozen out ([ARCHITECTURE freeze](ARCHITECTURE.md#version-10-architecture-freeze), [ADR-003](adr/ADR-003-bilstm-roadmap.md)). Research branches may experiment without changing defaults.

---

## 6. Versioning

| Artifact | Scheme |
|----------|--------|
| Constitution doc | Semver header in `idea.md` |
| Product architecture freeze | **Version 1.0** named freeze |
| Python package | `pyproject.toml` / `__version__` |
| HTTP API | `/v1` URL major |
| ADRs | Monotonic ADR-NNN |
| Git releases | Tags `vMAJOR.MINOR.PATCH` |

Package `0.x` may ship during foundation while constitution is `1.0.0`; first product release targets `v1.0.0` after Phase 19 gates (`idea.md` §40).

---

## 7. Release governance

1. Phase 19 (or release candidate process) verifies Acceptance Criteria in `idea.md` §44.  
2. Quality gates in [quality.md](quality.md) evaluated; where progressive phase floors in `idea.md` are lower mid-program, Phase 19 seeks quality.md bar.  
3. Changelog entry required.  
4. Annotated git tag.  
5. Deploy only from tagged artifacts.  

---

## 8. Documentation obligations

| Event | Required updates |
|-------|------------------|
| Phase complete | `docs/phases/phase-N.md` |
| Architecture decision | ADR + possibly DDR in `idea.md` |
| Agent behavior change | `.cursor/rules/*` and/or `SKILLS.md` |
| API contract evolution | `docs/api/*` |
| Release | `CHANGELOG.md` + tag |

Navigation hub: [docs/index.md](index.md).

---

## 9. Compliance for agents

Cursor agents **must**:

1. Treat `idea.md` as supreme.  
2. Read ADRs when domain decisions exist.  
3. Follow [SKILLS.md](../.cursor/SKILLS.md) reading order.  
4. Run Definition of Done ([21-definition-of-done.md](../.cursor/rules/21-definition-of-done.md)).  
5. Refuse Version 1.0 freeze violations.  

---

## 10. Related documents

- [Documentation index](index.md)  
- [ADR catalog](adr/README.md)  
- [Architecture overview](ARCHITECTURE.md)  
- [Roadmap](ROADMAP.md)  
- [Quality metrics](quality.md)  
- [Phase reports](phases/README.md)  
- [Research policy](../research/README.md)  
- [idea.md](../idea.md)  
