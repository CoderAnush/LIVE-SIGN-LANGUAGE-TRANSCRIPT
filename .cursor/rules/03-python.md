# 03 — Python Standards

**Title:** SignVerse Python Coding Standards  
**Purpose:** Unify Python style, typing, errors, config, and layout across `src/signverse`, `apps/api`, `apps/worker`, and tests.  
**Authority:** `idea.md` §15, DDR-015; toolchain Ruff, Black, mypy, Pytest.  

---

## 1. Purpose

Make Python code type-safe, readable, configurable, and testable by default.

---

## 2. Responsibilities

- Define naming, typing, logging, exceptions, imports, and configuration rules.  
- Show correct file organization under the `src/` layout.  

---

## 3. Language and packaging

| Item | Rule |
|------|------|
| Version | Python **≥ 3.11** (`requires-python` in `pyproject.toml`) |
| Layout | `src/signverse` installable package |
| Entry CLI | `signverse = signverse.presentation.cli.main:app` |
| Public version | `signverse.__version__` single source |

```bash
pip install -e ".[dev,api]"
python -c "import signverse; print(signverse.__version__)"
```

---

## 4. Typing

**Rules:**

1. Annotate all public functions, methods, and module-level constants.  
2. Prefer built-in generics (`list[str]`, `dict[str, Any]`) over `typing.List`.  
3. Use `X | None` instead of `Optional[X]`.  
4. Use `Protocol` for ports (`typing.Protocol`, often `@runtime_checkable`).  
5. Avoid `Any` except at deliberate boundaries (e.g., YAML nodes before validation).  
6. Use `TypeAlias` / `type` statements for repeated shapes.  
7. Enable mypy on `src/signverse` no later than Phase 6 gate.

```python
def decode_greedy(logits: torch.Tensor, blank: int = 0) -> list[int]:
    ...
```

---

## 5. Dataclasses and models

| Use | When |
|-----|------|
| `@dataclass(slots=True)` | Domain value objects, pure models |
| `@dataclass(frozen=True, slots=True)` | Immutable packets/features tokens |
| Pydantic `BaseModel` | Config, HTTP schemas, validated external I/O |

Do not put Pydantic models in deepest domain if they pull validation framework into pure tests unnecessarily—HTTP schemas stay in presentation/application schemas.

Enums: prefer `enum.StrEnum` over `(str, Enum)`.

---

## 6. Logging

- Use `signverse.infrastructure.logging.configure_logging` / `get_logger`.  
- No bare `print` in library code.  
- Include `session_id` / `request_id` when available.  
- Never log raw frame bytes, tokens, or passwords.

```python
logger = get_logger(__name__)
logger.info("frame_dropped session_id=%s reason=%s", session_id, reason)
```

JSON logs controlled by config key `logging.json_logs` (not pydantic field name `json`).

---

## 7. Exceptions

Hierarchy lives in `domain/common.py` (extend carefully):

| Type | Use |
|------|-----|
| `SignVerseError` | Base |
| `ConfigurationError` | Bad/missing config |
| `NotImplementedPortError` | Port not wired in this phase |

Rules:

- Raise domain/application errors with `.code` machine strings.  
- Convert to HTTPException only in presentation.  
- Do not use bare `except:`.  

---

## 8. Naming

| Kind | Style | Example |
|------|-------|---------|
| Modules/files | snake_case | `transcript_assembler.py` |
| Packages | snake_case | `signverse.ml.decode` |
| Classes | PascalCase | `SessionOrchestrator` |
| Functions/methods | snake_case | `create_session` |
| Constants | UPPER_SNAKE | `DEFAULT_BLANK_INDEX` |
| Protocols | `I` prefix | `IContinuousRecognizer` |
| Private | `_leading` | `_queue` |

---

## 9. Formatting and lint

| Tool | Role |
|------|------|
| Ruff | lint (E,F,I,UP,B) |
| Black | format (or ruff format if team standardizes later—keep CI consistent) |
| Line length | 100 |

```bash
ruff check src tests apps
black src tests apps
```

---

## 10. Imports

Order (Ruff isort-compatible):

1. stdlib  
2. third party  
3. `signverse.*` absolute  

Rules:

- Absolute imports inside package: `from signverse.domain.session import Session`.  
- No star imports.  
- No circular imports; resolve by moving shared types to domain.  

---

## 11. Configuration and environment variables

**Filesystem:**

- Load from `configs/default.yaml` + optional `configs/modes/{mode}.yaml`.  
- Use `ConfigurationManager` / `SignVerseSettings` patterns.  

**Env vars:**

- Prefix `SIGNVERSE_` for app overrides.  
- Secrets only via env / secret manager—never YAML committed secrets.  
- Provide `.env.example` without real secrets.  

**Rules:**

- No hardcoded `C:\Users\...` or `/home/...`.  
- Resolve repo root via config discovery (existing helper) or DI of paths.  

```yaml
# configs/default.yaml
paths:
  data_dir: data
  models_dir: models
  artifacts_dir: artifacts
```

---

## 12. File organization

```text
src/signverse/
  domain/           # pure
  ports/            # protocols
  application/      # use cases + config models
  infrastructure/   # adapters
  presentation/     # cli, api bindings
  ml/               # models train decode (phased)
  data/             # datasets (phased)
  mlops/            # tracking helpers (phased)
```

One public idea per module when practical. Avoid `utils.py` grab-bags; prefer `signverse.application.features.normalize`.

---

## 13. Rules summary

1. Python ≥ 3.11.  
2. Full annotations on public surface.  
3. Domain pure.  
4. Structured logging only.  
5. Typed errors with codes.  
6. Config-driven paths.  
7. Ruff/Black clean in CI.  
8. Tests co-land with features.  

---

## 14. Best practices

- Prefer pure functions for landmark math to maximize unit tests without MediaPipe.  
- Keep CLI thin: parse args → call application service.  
- Use `slots=True` dataclasses for hot path objects when immutable.  

---

## 15. Examples

**Good config access**

```python
port = config.get("api.port", 8000)
settings = config.settings(mode="development")
```

**Bad config access**

```python
MODELS = "/Users/me/Desktop/weights/best.pt"
```

---

## 16. Cross-references

- Architecture: `02-architecture.md`  
- Testing: `13-testing.md`  
- Backend: `09-backend.md`  
- Security: `16-security.md`  
