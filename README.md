# SignVerse AI

### Real-Time Continuous Sign Language Transcription Platform using Deep Learning

**From continuous signing to living text — in real time.**

SignVerse AI is a greenfield, industry-oriented platform that converts continuous sign language video streams into low-latency text transcripts. It is **not** an isolated alphabet classifier demo.

> **Canonical authority:** [`idea.md`](idea.md) — Master Engineering Specification (v1.0.1, product architecture **Version 1.0 frozen**).  
> **Documentation hub:** [`docs/index.md`](docs/index.md) · **Governance:** [`docs/governance.md`](docs/governance.md) · **ADRs:** [`docs/adr/`](docs/adr/) · **Agents:** [`.cursor/SKILLS.md`](.cursor/SKILLS.md)  
> If any implementation conflicts with `idea.md`, **`idea.md` always wins.**  
> Every phase begins by reading `idea.md` before any architectural or code decision.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Phase%204%20Perception-informational)](docs/phases/phase-4.md)
[![SSoT](https://img.shields.io/badge/SSoT-idea.md-111111)](idea.md)

---

## Current phase

**Phase 4 — Computer Vision Perception Layer (complete)**

- Canonical `HolisticLandmarks` / frame extraction results  
- MediaPipe adapters isolated (`signverse.perception.mediapipe`); synthetic backend for CI  
- CLI: `signverse perception …`  
- Docs: [`docs/perception/`](docs/perception/README.md) · report: [`docs/phases/phase-4.md`](docs/phases/phase-4.md)

Phases **0–3** remain (foundation, datasets, annotations, video). **No** feature engineering, sequences, or training yet.

```bash
python -m signverse perception info
python -m signverse perception extract -o landmarks.json -n 5 -b synthetic
python -m signverse video list
```

---

## Quick start

```bash
# Python 3.11+
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

pip install -e ".[dev]"
pytest
signverse version
```

API skeleton (health only):

```bash
pip install -e ".[api]"
uvicorn apps.api.main:app --reload --app-dir .
```

---

## Repository layout

See **Part IV** of [`idea.md`](idea.md) for the canonical tree. High level:

| Path | Role |
|------|------|
| `idea.md` | Single source of truth |
| `src/signverse/` | Core package (`data/`, `annotations/`, `video/`, …) |
| `configs/datasets/` | Per-corpus dataset YAML |
| `data/` | Local dataset layout (payloads gitignored) |
| `apps/api` | FastAPI entry skeleton |
| `apps/web` | Frontend placeholder (later phases) |
| `configs/` | YAML configuration |
| `tests/` | pytest suite |
| `models/`, `artifacts/` | Local runtime dirs (gitignored content) |

---

## Documentation

| Document | Purpose |
|----------|---------|
| [`docs/index.md`](docs/index.md) | **Documentation navigation hub** |
| [`idea.md`](idea.md) | Binding engineering constitution (SSoT) |
| [`docs/governance.md`](docs/governance.md) | Authority chain, approvals, ownership |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Architecture overview + Version 1.0 freeze |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | 20-phase roadmap index |
| [`docs/adr/`](docs/adr/) | Architecture Decision Records |
| [`docs/api/`](docs/api/) | REST / WebSocket contract documentation |
| [`docs/quality.md`](docs/quality.md) | Engineering quality metrics |
| [`docs/datasets/`](docs/datasets/) | Dataset management docs |
| [`docs/annotations/`](docs/annotations/) | Canonical annotation layer |
| [`docs/video/`](docs/video/) | Video infrastructure layer |
| [`docs/perception/`](docs/perception/) | Landmark perception layer |
| [`docs/phases/`](docs/phases/) | Phase reports |
| [`CHANGELOG.md`](CHANGELOG.md) | Release notes |
| [`.cursor/SKILLS.md`](.cursor/SKILLS.md) | Cursor agent entry point |

---

## License

MIT — see [LICENSE](LICENSE).
