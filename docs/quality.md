# Engineering Quality Metrics

**Project:** SignVerse AI  
**Purpose:** Measurable quality bar for engineering and release readiness.  
**Authority relationship:**

| Document | Role |
|----------|------|
| [`idea.md`](../idea.md) §36 | Phase-progressive coverage floors (mandatory mid-program) |
| **This document** | Enterprise quality bar used for hardening / Phase 19 / product release |
| [`.cursor/rules/13-testing.md`](../.cursor/rules/13-testing.md) | How tests are written |
| [`.cursor/rules/17-performance.md`](../.cursor/rules/17-performance.md) | Performance engineering practice |

When mid-phase gates and this document differ, **phase gates from `idea.md` apply during intermediate phases**. Release candidates should satisfy **this document’s targets** unless an Accepted ADR documents a temporary exception.

---

## 1. Quality targets (summary)

| Metric | Target | Gate |
|--------|--------|------|
| Test coverage | **≥ 90%** line coverage on `src/signverse` for release | Phase 19 / RC |
| Typing | **100%** of public APIs annotated; mypy clean for `src/signverse` | Phase 6+ expanding → RC full |
| Public API documentation | **100%** of public routes and exported public functions documented | Continuous |
| Ruff | **0 errors** | Every CI |
| Black (or agreed formatter) | **100%** formatted / `--check` clean | Every CI |
| CI | **Passing** on `main` | Continuous |
| Latency (critical stage budget) | **< 150 ms** — see §5 | Ref GPU, measured |
| FPS | **≥ 25** sustained capture/processing under config when HW allows | Ref GPU demo path |
| Memory budget | See §6 | Measured |
| Inference budget | See §7 | Measured |
| Complexity | See §8 | Review |

---

## 2. Test coverage

| Scope | Target |
|-------|--------|
| Release (`src/signverse`) | ≥ 90% lines |
| New PR delta | Prefer ≥ 90% on changed statements when measurable |
| Mid-phases | Obey `idea.md` floors (70% → 80%) until RC |

Exclusions must be explicit in coverage config (generated code only).

**Command example:**

```bash
pytest --cov=signverse --cov-report=term-missing
```

---

## 3. Typing

| Rule | Target |
|------|--------|
| Public functions/methods | 100% annotated |
| `mypy` on `src/signverse` | clean (no errors) for RC |
| TypeScript app | `strict` true; no implicit `any` |

---

## 4. Documentation completeness

| Surface | Target |
|---------|--------|
| Public Python APIs | Docstrings (Google style) |
| REST/WS routes | OpenAPI summary + description when implemented |
| Phase exits | `docs/phases/phase-N.md` present |
| ADRs | All Accepted architectural forks recorded |

“Public API documentation 100%” means no undocumented public symbol in package export surface or HTTP route.

---

## 5. Latency

### Definitions

| Budget | Meaning | Target |
|--------|---------|--------|
| **Critical stage budget** | Sum of perception feature step for one frame + model forward for current window + CTC greedy decode on reference GPU implementation | **< 150 ms** |
| **Client-visible partial P50** | Full path including network to first partial event (`idea.md` NFR) | ≤ 500 ms (constitution NFR) |

Both matter: the 150 ms stage budget exists so the system can meet UX latency with headroom; constitution NFRs remain mandatory.

---

## 6. FPS

| Metric | Target |
|--------|--------|
| Sustainable processing FPS (Ref GPU, configured resolution) | **≥ 25** when capture requests ≥ 25 FPS |
| Minimum useful interactive rate | 15 FPS (`idea.md` admits 15–30 range) |

If hardware is CPU-only, document tier failure honestly; do not claim Ref GPU numbers.

---

## 7. Memory budget

| Component | Guidance |
|-----------|----------|
| Per-session frame queue | Hard-capped (`realtime.max_frame_queue`) |
| Feature ring buffer | Bounded; O(window) not O(session lifetime unbounded) |
| API process RSS (idle, one model loaded) | Track and publish in Phase 17+; alert on regressions >20% without ADR |
| Peak during peak load test | Recorded in release performance JSON |

Ephemeral mode must release frame buffers after feature extract.

---

## 8. Inference budget

| Item | Budget direction |
|------|------------------|
| Live path beam | Prefer greedy (`beam_width=1`) unless ADR |
| LM on partials | Prefer finals-only for language model when latency tight |
| Concurrent sessions per GPU | Measure; scale out workers rather than unbounded packing |
| Cold start | Warmup allowed; exclude from steady-state SLO |

---

## 9. Code complexity targets

| Metric | Target |
|--------|--------|
| Function length | Prefer < 50 lines; review above 80 |
| Cyclomatic complexity | Prefer ≤ 10 per function for new code |
| Module god-objects | Forbidden (routers that train models, etc.) |
| Duplication | No copy-paste without ADR + removal date |

Agents should prefer extraction over growing orchestrators.

---

## 10. Lint / format / CI

| Tool | Target |
|------|--------|
| Ruff | 0 errors |
| Black (or locked formatter) | 100% check clean |
| GitHub Actions CI | green on `main` and PRs |
| Secret scan | no credentials in git |

---

## 11. Measurement & reporting

Release candidates publish:

- Coverage report artifact  
- `artifacts/eval/<run>/metrics.json` (gitignored content)  
- Latency percentiles + hardware tier  
- CI URL / commit SHA  

See [performance rules](../.cursor/rules/17-performance.md) and [monitoring rules](../.cursor/rules/19-monitoring.md).

---

## 12. Related documents

- [Governance](governance.md)  
- [Architecture](ARCHITECTURE.md)  
- [Phase reports](phases/README.md)  
- [idea.md](../idea.md)  
- [Cursor DoD](../.cursor/rules/21-definition-of-done.md)  
