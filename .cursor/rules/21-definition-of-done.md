# 21 — Definition of Done

**Title:** SignVerse Definition of Done  
**Purpose:** Exhaustive completion checklist for tasks and phases.  
**Authority:** [`idea.md`](../../idea.md) §45; Project Constitution C-08–C-11.  

---

## 1. Purpose

A change is not “done” when it merely runs once locally. It is done when architecture, quality, docs, and process gates pass.

---

## 2. Responsibilities

- Provide copy-pastable checklists for agents and reviewers.  

---

## 3. Exhaustive checklist

### 3.1 Architecture

- [ ] Change matches active phase in `idea.md`  
- [ ] Clean Architecture dependency direction respected  
- [ ] New capabilities use ports where side effects / ML / IO appear  
- [ ] No absolute filesystem paths  
- [ ] No revival of discarded MobileNet prototype patterns  
- [ ] Feature schema / model version constraints honored when relevant  

### 3.2 Correctness

- [ ] Behavior matches stated requirements / user task  
- [ ] Edge cases handled (empty frames, missing hands, empty sessions)  
- [ ] Fail-fast validation for bad config and illegal states  

### 3.3 Tests

- [ ] New/changed behavior covered by automated tests  
- [ ] `pytest` passes  
- [ ] Coverage floor for phase met on touched packages (`13-testing.md`)  
- [ ] No intentional skip without marker + reason  
- [ ] GPU tests not required on default CI  

### 3.4 Typing

- [ ] Public Python APIs annotated  
- [ ] TypeScript strict compliant for UI changes  
- [ ] mypy clean for package when gate enabled  

### 3.5 Lint and format

- [ ] Ruff clean on touched paths  
- [ ] Black/format policy satisfied  
- [ ] No dead imports  

### 3.6 Code health

- [ ] No unjustified duplicated logic  
- [ ] No dead code left behind  
- [ ] No placeholder `pass` pretending to implement product APIs  
- [ ] No commented-out zombied blocks  
- [ ] Secrets / weights / datasets not added  

### 3.7 Documentation

- [ ] Public functions/classes documented  
- [ ] OpenAPI descriptions updated for new routes  
- [ ] Phase report updated if phase-finishing  
- [ ] CHANGELOG entry when user-facing (Phase 1+)  
- [ ] `.cursor` rules updated if process knowledge changed  

### 3.8 Decision log

- [ ] DDR added/amended if architecture changed  
- [ ] `idea.md` narrative reconciled with DDR  

### 3.9 Security and privacy

- [ ] Ephemeral media default preserved unless intentional opt-in  
- [ ] AuthZ checked for data access paths  
- [ ] Inputs validated  

### 3.10 Observability (when stage exists)

- [ ] Useful logs without secrets  
- [ ] Metrics for new hot paths if Phase 17+  

### 3.11 Process

- [ ] Phase ritual start readings completed  
- [ ] Exit criteria from `idea.md` phase section satisfied  
- [ ] Residual risks listed for the user  

---

## 4. Fast DoD (small fixes)

For typo-level fixes:

- [ ] Tests still pass  
- [ ] No architecture breach  
- [ ] No secret leakage  

---

## 5. Rules

1. Agents must not claim phase completion without the phase report.  
2. Failing checks block “done” status even if feature “works”.  
3. User acceptance does not waive security or secret rules.  

---

## 6. Best practices

- Paste this checklist into PR bodies for large phases.  
- Check boxes with evidence (command output summaries).  

---

## 7. Examples

**Done statement**

```text
Definition of Done: satisfied.
pytest 10 passed; ruff clean; phase-0 report updated earlier.
No DDR required (no architecture change).
```

**Not done**

```text
Model trains on laptop but no tests, no config recipe, checkpoint path hardcoded.
```

---

## 8. Cross-references

- Phase rules: `20-phase-rules.md`  
- Testing: `13-testing.md`  
- idea.md §45  
