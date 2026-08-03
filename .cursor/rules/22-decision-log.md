# 22 — Decision Log (DDR) Process

**Title:** Design Decision Records for SignVerse  
**Purpose:** Explain how architectural decisions are numbered, written, approved, and kept in force.  
**Authority:** [`idea.md`](../../idea.md) Design Decision Log + Constitution C-11; DDR-001+; human-facing ADRs in [`docs/adr/`](../../docs/adr/README.md); process in [`docs/governance.md`](../../docs/governance.md).  

---

## 1. Purpose

Prevent silent architecture drift. Every durable design fork is recorded as:

| Type | Location | Role |
|------|----------|------|
| **DDR** | `idea.md` Design Decision Log | Constitution locks (binding) |
| **ADR** | `docs/adr/ADR-NNN-*.md` | Lifecycle, review history, detailed narrative |

This file instructs agents on DDR hygiene. **Also create an ADR** for any new architecture decision (template `docs/adr/ADR-000-template.md`). Existing Accepted ADRs: ADR-001 scope, ADR-002 Holistic, ADR-003 Bi-LSTM roadmap / v1 freeze.

---

## 2. Responsibilities

- Numbering scheme  
- Template  
- Examples  
- How code PRs reference DDRs  
- How `.cursor` rules stay synchronized  

---

## 3. Decision numbering

| Item | Rule |
|------|------|
| Format | `DDR-XXX` zero-padded 3 digits |
| Sequence | Monotonic integers; do not reuse IDs |
| Location | `idea.md` → Design Decision Log |
| Amendments | Keep original ID; add amendment subsection with date, or supersede explicitly |

Next ID after `DDR-016` is `DDR-017`.

---

## 4. Mandatory template

Copy into `idea.md`:

```markdown
### DDR-0XX — <short title>

| Field | Content |
|-------|---------|
| Decision ID | DDR-0XX |
| Date | YYYY-MM-DD |
| Problem | What force or choice requires a decision? |
| Alternatives | Option A; Option B; Option C |
| Chosen Solution | What we will do |
| Reason | Why this beats alternatives for SignVerse |
| Consequences | Costs, constraints, follow-on work |
```

Optional fields when useful: Status (`Proposed`/`Accepted`/`Superseded`), Related REQs, Supersedes.

---

## 5. When a DDR is required

Create or amend a DDR if the change:

- swaps major libraries or appointed model family  
- changes privacy default  
- introduces a new service boundary or data store  
- breaks API compatibility strategy  
- alters train/serve feature contracts  
- expands or removes phase goals in `idea.md`  
- reintroduces previously banned approaches  

Not required for:

- pure refactors preserving behavior  
- bug fixes aligning code to an existing DDR  
- doc typos  

---

## 6. Workflow for architecture changes

```mermaid
flowchart TD
  A[Need design choice] --> B[Read idea.md related DDRs]
  B --> C[Draft new DDR in branch]
  C --> D[Update idea.md narrative sections]
  D --> E[Update .cursor rules if agent-facing]
  E --> F[Implement code]
  F --> G[PR cites DDR-0XX]
```

**Order:** document decision **before** conflicting implementation lands on `main`.

---

## 7. Examples (existing — do not re-litigate lightly)

| ID | Summary |
|----|---------|
| DDR-001 | Monorepo |
| DDR-002 | Modular monolith first |
| DDR-003 | Clean Architecture + ports |
| DDR-004 | Continuous product path |
| DDR-005 | MediaPipe Holistic perception |
| DDR-006 | PyTorch training |
| DDR-007 | Model roadmap RNN→Bi-LSTM→Attn→CTC→LM |
| DDR-008 | CTC alignment |
| DDR-009 | FastAPI + WS |
| DDR-010 | React+TS+Tailwind |
| DDR-011 | Postgres + Redis |
| DDR-012 | DVC + MLflow |
| DDR-013 | ONNX + TensorRT path |
| DDR-014 | Ephemeral media default |
| DDR-015 | Ruff/Black/mypy/Pytest |
| DDR-016 | Greenfield; discard prototype |

Full text: `idea.md` Design Decision Log.

### Example of a future DDR (illustrative only)

```markdown
### DDR-017 — Beam search off by default for live path

| Field | Content |
|-------|---------|
| Decision ID | DDR-017 |
| Date | 2026-09-01 |
| Problem | Beam search improves WER but blows partial latency budget |
| Alternatives | Always beam; adaptive beam; greedy live / beam offline |
| Chosen Solution | Greedy default live; beam config only offline/batch |
| Reason | Meet REQ-NFR latency on reference GPU |
| Consequences | Need dual decode configs; document quality gap |
```

---

## 8. Documenting architecture changes in code

- Comment only for local invariants: `# per DDR-014: do not persist frames`.  
- PR body: `Implements DDR-017`.  
- Model cards cite training DDRs when relevant.  

---

## 9. Supersession

When replacing a decision:

1. Mark old DDR `Superseded by DDR-0YY`.  
2. Write new DDR with comparison.  
3. Patch all dependent docs/rules.  
4. Migrate code; delete dead paths.  

---

## 10. Rules

1. Binding DDRs live in `idea.md`, not only in chat.  
2. Agents must not implement architecture that contradicts Accepted DDRs.  
3. Keep DDR titles search-friendly.  
4. Prefer updating consequences over rewriting history silently.  

---

## 11. Best practices

- One decision per DDR.  
- Capture rejected alternatives honestly.  
- Link REQs.  

---

## 12. Cross-references

- Constitution C-11  
- Skills update procedure: `.cursor/SKILLS.md` §12  
- idea.md Design Decision Log  
