# 14 — Documentation

**Title:** SignVerse Documentation Standards  
**Purpose:** Keep human and agent documentation accurate, navigable, and non-conflicting with `idea.md`.  
**Authority:** [`idea.md`](../../idea.md) §37; C-04; REQ-DOC-*.  

---

## 1. Purpose

Define where truth lives, how Markdown is written, and how code comments/docstrings interact with specs.

---

## 2. Responsibilities

- Hierarchy of docs: `idea.md` > `.cursor/*` > `docs/*` > README.  
- Standards for API docs, changelog, phase reports, comments.  

---

## 3. Documentation hierarchy

| Rank | Artifact | Role |
|------|----------|------|
| 1 | `idea.md` | Binding SSoT + Version 1.0 freeze |
| 2 | `docs/adr/*` Accepted ADRs | Reviewable architecture decisions |
| 3 | `docs/governance.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md` | Process + maps |
| 4 | `.cursor/SKILLS.md` + rules | Agent operating knowledge base |
| 5 | `docs/phases/phase-N.md` | Phase evidence |
| 6 | `docs/api`, `research/`, quality | Domain documentation |
| 7 | `docs/index.md` | Navigation hub |
| 8 | `README.md` | Thin onboarding pointer |
| 9 | Code docstrings | Local API truth |

If 3–6 conflict with 1, fix them or amend `idea.md` via DDR.

---

## 4. Markdown standards

1. Title H1 once per file.  
2. Short purpose section near top.  
3. Tables for matrices; mermaid for flows.  
4. Relative links between repo docs.  
5. No TODO/placeholder sections in committed binding docs.  
6. Prefer present tense, imperative for rules.  
7. Wrap long lines reasonably for review.  

---

## 5. README

- Product one-liner, badges optional.  
- Point to `idea.md` as authority.  
- Install + quickstart only.  
- Do not paste full architecture into README.  

---

## 6. Architecture docs

- Diagrams under `docs/architecture/` may export mermaid from `idea.md`.  
- Must cite DDR IDs when recording deviations.  

---

## 7. API docs

- OpenAPI is machine contract.  
- Human guides in `docs/api/` explain auth, WS, examples.  
- Keep examples synchronized with schemas.  

---

## 8. Changelog

- `CHANGELOG.md` from Phase 1 onward.  
- Keep a Changelog style: Added, Changed, Fixed, Security.  
- Reference phase IDs for major drops.  

---

## 9. Phase reports

Every finished phase: `docs/phases/phase-N.md` containing:

- status  
- deliverables evidence  
- tests run  
- deviations  
- exit criteria checklist  

`REQ-DOC-001`.

---

## 10. Comments and docstrings

| Use comments for | Not for |
|------------------|---------|
| Non-obvious invariants | Restating the code |
| DDR references | Large design essays (use docs) |
| Perf pitfalls | Commented-out dead code (delete) |

Python public APIs: Google-style docstrings.

```python
def assemble_final(text: str, sequence: int) -> TranscriptSegment:
    """Create a committed transcript segment.

    Args:
        text: Grammar-processed text for the segment.
        sequence: Monotonic session sequence number.

    Returns:
        A FINAL transcript segment ready to publish.
    """
```

TypeScript exported functions: TSDoc where non-obvious.

---

## 11. Rules

1. Documentation is part of Definition of Done.  
2. Never invent requirements only in chat—write them into `idea.md` if binding.  
3. Update `.cursor/rules` when agent-facing process changes.  
4. Keep knowledge base free of secrets.  

---

## 12. Best practices

- Link REQ/DDR IDs in PR descriptions.  
- Prefer one source for metrics definitions (`idea.md` §22).  
- Delete obsolete docs rather than leaving contradictions.  

---

## 13. Examples

**Good phase report excerpt**

```markdown
## Exit criteria
- [x] PHASE-2 media timestamps monotonic
- [x] pytest tests/unit/test_media.py
```

---

## 14. Cross-references

- Skills entry: `.cursor/SKILLS.md`  
- Decision log process: `22-decision-log.md`  
- idea.md §37  
