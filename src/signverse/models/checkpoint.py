"""Checkpoint save / load (torch + pure JSON)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from signverse.models.backends.pure_rnn import pure_save_checkpoint
from signverse.models.exceptions import ModelCheckpointError
from signverse.models.utils import ensure_path


class CheckpointManager:
    def __init__(self, directory: Path | str) -> None:
        self.directory = ensure_path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def path(self, name: str) -> Path:
        return self.directory / name

    def save(
        self,
        name: str,
        *,
        model: Any,
        optimizer: Any | None = None,
        scheduler: Any | None = None,
        epoch: int,
        metrics: dict[str, Any] | None = None,
        config: dict[str, Any] | None = None,
        extra: dict[str, Any] | None = None,
    ) -> Path:
        # pure backend models
        if hasattr(model, "state_dict") and not hasattr(model, "parameters"):
            return pure_save_checkpoint(
                self.path(name if name.endswith(".json") else f"{name}.json"),
                model,
                epoch=epoch,
                metrics=metrics or {},
                config=config or {},
            )
        from signverse.models.utils import require_torch

        torch = require_torch()
        payload: dict[str, Any] = {
            "epoch": epoch,
            "model_state": model.state_dict(),
            "metrics": metrics or {},
            "config": config or {},
            "architecture": getattr(model, "architecture_name", "unknown"),
            "backend": "torch",
        }
        if optimizer is not None:
            payload["optimizer_state"] = optimizer.state_dict()
        if scheduler is not None:
            payload["scheduler_state"] = scheduler.state_dict()
        if extra:
            payload["extra"] = extra
        path = self.path(name)
        try:
            torch.save(payload, path)
        except Exception as exc:  # noqa: BLE001
            raise ModelCheckpointError(f"Failed to save checkpoint {path}: {exc}") from exc
        meta = path.with_suffix(path.suffix + ".meta.json")
        meta.write_text(
            json.dumps(
                {
                    "path": str(path),
                    "epoch": epoch,
                    "metrics": metrics or {},
                    "architecture": payload["architecture"],
                },
                indent=2,
                sort_keys=True,
                default=str,
            )
            + "\n",
            encoding="utf-8",
        )
        return path

    def load(
        self,
        path: Path | str,
        *,
        model: Any,
        optimizer: Any | None = None,
        scheduler: Any | None = None,
        map_location: str | Any = "cpu",
    ) -> dict[str, Any]:
        ckpt_path = ensure_path(path)
        if not ckpt_path.is_file():
            raise ModelCheckpointError(f"Checkpoint not found: {ckpt_path}")
        if ckpt_path.suffix == ".json" or "backend" in ckpt_path.read_text(encoding="utf-8")[:200]:
            # try pure JSON first for .json
            try:
                text = ckpt_path.read_text(encoding="utf-8")
                if text.lstrip().startswith("{"):
                    payload = json.loads(text)
                    if payload.get("backend") == "pure" or "model_state" in payload:
                        model.load_state_dict(payload["model_state"])
                        return dict(payload)
            except (UnicodeDecodeError, json.JSONDecodeError, TypeError):
                pass
        from signverse.models.utils import require_torch

        torch = require_torch()
        try:
            payload = torch.load(ckpt_path, map_location=map_location, weights_only=False)
        except TypeError:
            payload = torch.load(ckpt_path, map_location=map_location)
        except Exception as exc:  # noqa: BLE001
            raise ModelCheckpointError(f"Failed to load {ckpt_path}: {exc}") from exc
        model.load_state_dict(payload["model_state"])
        if optimizer is not None and "optimizer_state" in payload:
            optimizer.load_state_dict(payload["optimizer_state"])
        if scheduler is not None and "scheduler_state" in payload:
            scheduler.load_state_dict(payload["scheduler_state"])
        return dict(payload)
