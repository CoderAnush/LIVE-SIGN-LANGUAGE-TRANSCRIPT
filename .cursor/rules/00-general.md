# 00 — General Engineering Principles

**Title:** SignVerse General Rules  
**Purpose:** Define repository philosophy and non-negotiable engineering principles for all packages and apps.  
**Authority:** Subordinate to [`idea.md`](../../idea.md). Complements Project Constitution C-01–C-16.  
**Audience:** Every contributor and Cursor agent.

---

## 1. Responsibilities of this document

- Encode the repository’s engineering culture.  
- Translate abstract principles (SOLID, DRY, …) into **actionable SignVerse rules**.  
- Provide decision heuristics when multiple designs appear viable.  

---

## 2. Repository philosophy

SignVerse AI is built as a **product-grade platform**, not a research dump and not a course assignment.

| Attribute | Expectation |
|-----------|-------------|
| Intentional | Every module has a bounded reason to exist |
| Traceable | Decisions map to REQ/DDR/phase IDs in `idea.md` |
| Reproducible | Seeds, configs, data versions, model digests recorded |
| Observable | Logs/metrics exist before “maybe later” |
| Private by default | Media ephemeral unless opt-in |
| Continuous-first | Temporal sequences define the product |

**Greenfield rule:** The discarded MobileNet ASL demo is architecturally void (DDR-016). Do not port it.

---

## 3. Engineering principles (actionable)

### 3.1 Clean Architecture

**Rule:** Dependencies point **inward**. Domain never imports FastAPI, SQLAlchemy, Redis, OpenCV, MediaPipe, or PyTorch.

| Layer | May depend on |
|-------|----------------|
| domain | stdlib + pure typing |
| ports | domain |
| application | domain, ports |
| infrastructure | domain, ports, external libs |
| presentation | application, domain, schemas |

**Example (allowed):** application calls `IPerceptionEngine.extract`.  
**Example (forbidden):** `session.py` imports `mediapipe`.

Cross-ref: `idea.md` §10, `.cursor/rules/02-architecture.md`.

### 3.2 SOLID

| Letter | SignVerse application |
|--------|------------------------|
| **S**ingle responsibility | One module owns sequences **or** HTTP **or** CTC decode—not all three |
| **O**pen/closed | New model variants via new classes + config, not `if model_type` sprawl in orchestrators |
| **L**iskov | Any `IContinuousRecognizer` implementation must honor input/output contracts |
| **I**nterface segregation | Prefer small ports (`IClock`, `IMetricsSink`) over god interfaces |
| **D**ependency inversion | Application depends on Protocols in `ports/`; infrastructure supplies adapters |

### 3.3 DRY (Don’t Repeat Yourself)

- Share pure transforms in `application/features` or domain helpers.  
- Share API schemas between REST and WS via one schema module.  
- If duplication is temporary, file a short comment with DDR ID + removal phase.  

### 3.4 KISS (Keep It Simple)

- Prefer a working collate function with clear shapes over a mega-framework.  
- Prefer config flags over parallel code paths that never merge.  
- Complexity must buy measurable reliability, latency, or accuracy.

### 3.5 YAGNI (You Aren’t Gonna Need It)

- Do not implement Phase 15 auth tables during Phase 2.  
- Do not add Transformer encoders before a DDR replaces Bi-LSTM appointment.  
- Do not invent multi-region routing for a single-compose deploy.

### 3.6 Fail Fast

- Invalidate bad config at load time with `ConfigurationError`.  
- Reject feature schema mismatches before silent wrong inference.  
- Raise typed domain errors early; map them at the presentation edge.

```python
# Good: fail at composition root
if settings.paths.models_dir is None:
    raise ConfigurationError("paths.models_dir is required")

# Bad: discover None deep inside a hot loop
```

### 3.7 Dependency Injection

- Construct adapters in composition roots (`apps/api`, CLI, worker).  
- Pass ports into services via constructors.  
- Avoid service locators and hidden global model singletons without lifecycle control.

```python
class RecognitionService:
    def __init__(self, recognizer: IContinuousRecognizer) -> None:
        self._recognizer = recognizer
```

### 3.8 Reproducibility

Always record when training or evaluating:

| Artifact | Source |
|----------|--------|
| git commit | environment / MLflow tag |
| config hash | YAML + resolved env |
| dataset version | DVC / manifest |
| seed | explicit int in config |
| library versions | lock or environment dump |

### 3.9 Scalability

Design so inference workers scale out without shared mutable memory:

- session state in Redis/Postgres as phases introduce them  
- per-session queues with bounded depth  
- stateless API replicas behind NGINX  

### 3.10 Maintainability

- Public functions documented.  
- Names reveal intent (`assemble_partial_transcript`, not `proc`).  
- Deletes are welcome: remove dead code in the same change that replaces it.  

---

## 4. Coding philosophy

| Preference | Over |
|------------|------|
| Explicit types | Implicit Any |
| Pure functions for transforms | Hidden state in globals |
| Structured logs | print debugging left in trees |
| Config-driven thresholds | magic numbers in model code |
| Tests as specification | “works on my machine” |
| Small PRs by phase slice | multi-phase megadiffs |

---

## 5. Rules (checklist)

1. Read `idea.md` before architectural work.  
2. Put new interfaces in `ports/` before adapters.  
3. Keep domain pure.  
4. No absolute filesystem paths in source.  
5. No secrets in repo.  
6. No silent `pass` that pretends to implement product behavior.  
7. Prefer composition over inheritance for models and services.  
8. Measure performance claims with scripts under `scripts/`.  
9. Match naming to existing package style.  
10. Update documentation and DDR when principles force a structural change.  

---

## 6. Best practices

- Write the test that freezes a contract before refactoring across layers.  
- When unsure between two designs, choose the one that preserves port boundaries.  
- Log **decisions** (why a frame was dropped), not only outcomes.  
- Keep feature schema and model packages versioned together.  

---

## 7. Examples

### Good structure

```text
application/recognition_service.py   # use case
ports/interfaces.py                  # IContinuousRecognizer
infrastructure/inference/torch_runtime.py
presentation/api/routes/sessions.py
```

### Bad structure

```text
apps/api/main.py  # capture + mediapipe + torch + SQL + HTML all inline
```

---

## 8. Cross-references

| Topic | Location |
|-------|----------|
| Constitution | `idea.md` Project Constitution |
| Architecture | `02-architecture.md`, `idea.md` §§9–14 |
| Testing | `13-testing.md` |
| Phase ritual | `20-phase-rules.md` |
| DoD | `21-definition-of-done.md` |
