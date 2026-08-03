# 15 — Git Workflow

**Title:** SignVerse Git and Review Rules  
**Purpose:** Standardize branches, commits, PRs, merges, tags, and versioning.  
**Authority:** [`idea.md`](../../idea.md) §§38–40; REQ-GIT-*.  

---

## 1. Purpose

Make collaboration predictable and keep `main` releasable.

---

## 2. Responsibilities

- Branch naming, conventional commits, PR standards, merge rules, release tags.  

---

## 3. Branching strategy

| Branch | Purpose |
|--------|---------|
| `main` | protected product line |
| `phase/<n>-short-name` | phase delivery |
| `feat/<name>` | feature within phase |
| `fix/<name>` | bugfix |
| `hotfix/<name>` | production emergency |
| `research/<name>` | experiments; not auto-production |

Examples: `phase/3-perception-holistic`, `feat/ctc-beam-search`.

`REQ-GIT-002`: never force-push `main`.

---

## 4. Commit format

Conventional Commits preferred:

```text
<type>(optional-scope): <imperative summary>

<body referencing phase/DDR/REQ if useful>
```

| Type | Use |
|------|-----|
| feat | user-visible capability |
| fix | bug |
| docs | documentation |
| refactor | no behavior change intent |
| test | tests only |
| chore | tooling/build |
| perf | performance |
| ci | pipelines |

Rules:

- Subject ≤ ~72 chars, imperative mood.  
- One logical change when practical.  
- Do not commit secrets, datasets, weights (`REQ-GIT-003`).  

---

## 5. PR standards

PR description must include:

1. Phase / goal  
2. Summary of changes  
3. Tests run  
4. Docs updated (yes/no + paths)  
5. DDR IDs if architecture moved  
6. Risks / follow-ups  

Checklist excerpt:

- [ ] idea.md consulted  
- [ ] tests pass  
- [ ] no binaries  

---

## 6. Merge rules

| Rule | Detail |
|------|--------|
| CI green | required |
| Review | required when team >1; agents self-check DoD if solo |
| Strategy | squash or rebase; keep history understandable |
| Main | no direct pushes if protection enabled |

---

## 7. Release tags

- Semantic Versioning: `vMAJOR.MINOR.PATCH`  
- `0.x` pre-production; `1.0.0` after Phase 19 gates  
- Tag annotated: `git tag -a v1.0.0 -m "SignVerse AI v1.0.0"`  

---

## 8. Versioning surfaces

| Surface | Source |
|---------|--------|
| Python package | `pyproject.toml` / `signverse.__version__` |
| API | `/v1` path version |
| Feature schema | `feature_schema_version` |
| Models | name@version in registry |

Bump package version on user-facing releases, not every WIP commit.

---

## 9. Rules

1. Branch from latest `main`.  
2. Keep phase branches focused.  
3. Never rewrite published release tags.  
4. Large models via DVC/LFS policies only—not casual git add.  

---

## 10. Best practices

- Open draft PRs early for long phases.  
- Link issues if used.  
- Prefer smaller PRs to multi-thousand-line agent dumps.  

---

## 11. Examples

```text
feat(phase-10): add greedy CTC decoder and unit tests

Implements REQ-MODEL-004 decode path for continuous recognition.
```

---

## 12. Cross-references

- DoD: `21-definition-of-done.md`  
- Security: `16-security.md`  
- idea.md §§38–40  
