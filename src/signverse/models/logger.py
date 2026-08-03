"""Training logger (JSONL history)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from signverse.models.utils import ensure_path


class TrainLogger:
    def __init__(self, log_dir: Path | str | None = None) -> None:
        self.history: list[dict[str, Any]] = []
        self.log_dir = ensure_path(log_dir) if log_dir else None
        if self.log_dir is not None:
            self.log_dir.mkdir(parents=True, exist_ok=True)

    def log(self, record: dict[str, Any]) -> None:
        self.history.append(record)
        if self.log_dir is not None:
            path = self.log_dir / "history.jsonl"
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, sort_keys=True, default=str) + "\n")

    def save_summary(self, path: Path | str) -> Path:
        out = ensure_path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(self.history, indent=2, sort_keys=True, default=str) + "\n",
            encoding="utf-8",
        )
        return out
