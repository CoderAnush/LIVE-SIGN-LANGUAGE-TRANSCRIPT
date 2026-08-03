"""Model package utilities."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any

import yaml

from signverse.application.config import resolve_repo_root
from signverse.models.exceptions import ModelConfigError, ModelDependencyError


def ensure_path(path: Path | str) -> Path:
    return Path(path).expanduser().resolve()


def default_config_path(repo_root: Path | None = None) -> Path:
    root = repo_root or resolve_repo_root()
    return root / "configs" / "models" / "baseline_rnn.yaml"


def load_yaml_mapping(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ModelConfigError(f"Model config not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ModelConfigError(f"Model config root must be a mapping: {path}")
    return data


def require_torch() -> Any:
    try:
        import torch  # type: ignore[import-not-found]
    except ImportError as exc:  # pragma: no cover
        raise ModelDependencyError(
            "PyTorch is required for Phase 8 baseline RNN. "
            "Install with: pip install 'signverse[ml]' or pip install torch"
        ) from exc
    return torch


def set_seed(seed: int) -> None:
    random.seed(seed)
    try:
        import numpy as np  # type: ignore[import-not-found]

        np.random.seed(seed)
    except ImportError:
        pass
    torch = require_torch()
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def resolve_device(preference: str) -> Any:
    torch = require_torch()
    pref = preference.lower()
    if pref == "cpu":
        return torch.device("cpu")
    if pref == "cuda":
        if not torch.cuda.is_available():
            raise ModelConfigError("CUDA requested but not available")
        return torch.device("cuda")
    # auto
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")
