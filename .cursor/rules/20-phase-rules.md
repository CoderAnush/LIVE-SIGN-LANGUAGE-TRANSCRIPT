# 20 — Phase Execution Rules

**Title:** SignVerse Phase Ritual  
**Purpose:** Define exactly how every phase is started, executed, and closed.  
**Authority:** [`idea.md`](../../idea.md) Project Constitution C-03–C-04; detailed phases 0–19; `.cursor/SKILLS.md`.  

---

## 1. Purpose

Prevent phase bleed, ensure documentation evidence, and make multi-session agent work coherent.

---

## 2. Responsibilities

- Mandated reading list at phase start.  
- Mandated end-of-phase actions.  
- Acceptance alignment with `idea.md` phase tables.  

---

## 3. Phase map (0–19)

| Band | Phases | Theme |
|------|--------|-------|
| Foundation | 0–6 | Platform, media, perception, API |
| Models | 7–11 | RNN → Bi-LSTM → Attention → CTC → LM |
| Product | 12–15 | ONNX/TRT, web, TTS, DB/auth |
| Ops/Release | 16–19 | MLOps, monitoring, K8s, hardening |

Phase 0 is complete. Do not redo scaffolding unless repairing regressions.

Full definitions: `idea.md` phase sections.

---

## 4. Every phase MUST begin by reading

In order:

1. **`idea.md`**
   - Project Constitution  
   - Active phase: Objectives, Deliverables, Files expected, Success criteria, Exit criteria  
   - Relevant DDRs and REQs  
2. **`.cursor/SKILLS.md`**
3. **`.cursor/rules/20-phase-rules.md`** (this file)  
4. **Domain rules** for the phase (example: Phase 8 → `04-deep-learning.md` + `07-model-training.md`)  
5. **Decision log** sections in `idea.md` that touch the work  
6. **Previous phase report** `docs/phases/phase-(N-1).md`  
7. **Current phase report** if resuming in-progress work  
8. **Acceptance criteria** global (§44) only as context; phase exit criteria dominate  

Record the active **phase ID** in the agent’s plan before coding.

---

## 5. Execution rules during a phase

| Rule | Detail |
|------|--------|
| Scope lock | Implement only listed deliverables |
| Architecture fidelity | Ports/adapters, no domain leaks |
| No future models early | e.g., no CTC train code in Phase 2 |
| Config-driven | thresholds in YAML |
| Tests concurrent | write with features |
| Minimal diffs | avoid opportunistic refactors outside phase |

If blocked by a missing dependency from a later phase, implement a **port + fake** only when the phase text allows stubs; otherwise stop and escalate.

---

## 6. Acceptance criteria handling

- Translate phase **Success criteria** into a checklist in the working notes.  
- Map each deliverable to files + tests.  
- Do not mark success without running verification commands.  

---

## 7. Every phase MUST end with

### 7.1 Run tests and quality gates

```bash
pytest
ruff check src tests apps
# when enabled:
# black --check src tests apps
# mypy
```

Add phase-specific smoke scripts if defined.

### 7.2 Update documentation

| Doc | Action |
|-----|--------|
| `docs/phases/phase-N.md` | create/update completion report with evidence |
| `CHANGELOG.md` | entry from Phase 1+ |
| `idea.md` | only if architecture or phase definition changed (+ DDR) |
| `.cursor/rules/*` | if process knowledge changed |

### 7.3 Update roadmap status

- Mark phase complete in `docs/phases/phase-N.md` status line.  
- Do not edit future phase goals without DDR.  

### 7.4 Generate completion report

`docs/phases/phase-N.md` minimum sections:

1. Status (complete / partial)  
2. Objectives recalled  
3. Deliverables + file list  
4. Tests executed + results  
5. Success criteria checklist  
6. Exit criteria checklist  
7. Deviations / residual risks  
8. Next phase readiness note  

### 7.5 Decision log

If any architectural choice was made or changed → append/amend DDR per `22-decision-log.md`.

### 7.6 Definition of Done

Complete the checklist in `21-definition-of-done.md`.

### 7.7 Stop

Report phase exit to the user. Do not begin Phase N+1 without instruction.

---

## 8. Partial completion

If the user stops mid-phase:

- Leave tree consistent (no broken main path).  
- Document remaining items in the phase report as **open**.  
- CI should still pass.  

---

## 9. Multi-phase authorization

Only when the user explicitly requests spanning phases may agents deliver beyond the current phase. Still produce intermediate reports per phase completed.

---

## 10. Examples

**Phase start message pattern (agent internal)**

```text
Active phase: 3
Read: idea.md Phase 3, SKILLS, 06-feature-engineering, prior phase-2 report
Exit: Holistic features + schema + tests green
```

**Phase end message pattern**

```text
Phase 3 complete.
Tests: 42 passed
Report: docs/phases/phase-3.md
Open: none
Awaiting Phase 4.
```

---

## 11. Cross-references

- Skills: `.cursor/SKILLS.md`  
- DoD: `21-definition-of-done.md`  
- ideamd phases: `idea.md` §42 + detailed sections  
