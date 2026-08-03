# 13 — Testing

**Title:** SignVerse Testing Rules  
**Purpose:** Define philosophy, layers, coverage floors, and Pytest conventions.  
**Authority:** [`idea.md`](../../idea.md) §36; REQ-TEST-*; C-09.  

---

## 1. Purpose

Make automated tests the default safety net for continuous transcription systems where silent regressions are expensive.

---

## 2. Responsibilities

- Unit, integration, performance, regression, coverage, and Pytest standards.  

---

## 3. Testing philosophy

| Principle | Application |
|-----------|-------------|
| Tests document contracts | Port signatures + event shapes |
| Fast feedback | Unit tests dominate PR loops |
| Realism at boundaries | Integration for API/DB/WS |
| Determinism | Fixed seeds; no wall-clock flakiness |
| Privacy | No real user video required in CI |
| GPU optional | Mark and skip when absent |

`REQ-TEST-001`: no merge with red CI.

---

## 4. Test layers

```text
tests/
  unit/           # pure domain, features, decode, services with fakes
  integration/    # API + memory/postgres/redis
  contract/       # OpenAPI / schema
  e2e/            # browser with mocked media (later)
```

| Layer | Tools | Focus |
|-------|-------|-------|
| Unit | Pytest | domain, CTC collapse, normalize, orchestrator |
| Integration | Pytest + httpx/TestClient | sessions, WS |
| Contract | schemathesis optional | OpenAPI |
| Performance | scripts + optional pytest markers | latency budgets |
| Regression | golden transcripts on toy tensors | model decode stability |
| ML smoke | tiny tensors | shapes/train step |

---

## 5. Coverage goals

From `idea.md` §36.2 floors on packages touched by the phase:

| Phase range | Floor |
|-------------|-------|
| 0–2 | 70% |
| 3–6 | 75% |
| 7–12 | 80% for `ml` + decoding |
| 13–19 | 80% overall platform release gate |

Report coverage in PR for material phases.

---

## 6. Pytest conventions

| Topic | Rule |
|-------|------|
| Layout | mirror package paths when practical |
| Names | `test_<behavior>` |
| Fixtures | in `conftest.py` nearest need |
| Markers | `@pytest.mark.gpu`, `@pytest.mark.integration` |
| Async | pytest-asyncio if needed |
| Parametrize | for decode edge cases |

```bash
pytest
pytest -m "not gpu"
pytest tests/unit/test_ctc_decode.py -q
```

`pythonpath` includes `src` and repo root (`pyproject.toml`).

---

## 7. Unit tests

Must cover:

- domain transitions  
- config load/merge  
- feature normalize/mask  
- CTC collapse  
- transcript partial/final policy  
- pure language rewrites  

Use fakes for ports.

---

## 8. Integration tests

- FastAPI TestClient health already Phase 0.  
- Later: session create + WS with fake recognizer.  
- Prefer testcontainers for Postgres/Redis when heavy.  

---

## 9. Performance tests

- Not every PR.  
- Release candidates: `scripts/` benchmarks producing JSON under `artifacts/`.  
- Assert soft budgets with tier skips on CPU.  

---

## 10. Regression tests

- Freeze toy logits → expected gloss strings.  
- Fail on unexpected decode changes without explicit golden update.  

---

## 11. Rules

1. New public behavior ships with tests in the same change.  
2. No network in unit tests.  
3. No multi-GB fixtures.  
4. Flaky tests must be fixed or quarantined with owner—never ignored silently.  
5. GPU tests never required on free CI runners.  

---

## 12. Best practices

- Arrange-Act-Assert clarity.  
- One logical assertion theme per test.  
- Prefer property tests for normalize scaling invariances.  

---

## 13. Examples

```python
def test_ctc_collapse_removes_blanks_and_duplicates() -> None:
    assert collapse([0, 1, 1, 0, 2], blank=0) == [1, 2]
```

---

## 14. Cross-references

- DoD: `21-definition-of-done.md`  
- Phase ritual: `20-phase-rules.md`  
- CI: `.github/workflows/ci.yml`  
