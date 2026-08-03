"""Model export: PyTorch weights, ONNX interface, TorchScript interface, pure JSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from signverse.models.backends.pure_rnn import PureBaselineRNN
from signverse.models.config import TrainConfig
from signverse.models.exceptions import ModelExportError
from signverse.models.types import ExportBackend
from signverse.models.utils import ensure_path


class ModelExporter:
    def __init__(self, config: TrainConfig | None = None) -> None:
        self.config = config or TrainConfig()

    def export(
        self,
        model: Any,
        destination: Path | str,
        *,
        backend: ExportBackend | str = ExportBackend.PYTORCH,
        opset: int = 17,
    ) -> Path:
        resolved = ExportBackend(backend) if not isinstance(backend, ExportBackend) else backend
        out = ensure_path(destination)
        out.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(model, PureBaselineRNN):
            # pure always exports JSON weights
            path = out if out.suffix == ".json" else out.with_suffix(".json")
            path.write_text(
                json.dumps(
                    {
                        "backend": "pure",
                        "architecture": model.architecture_name,
                        "model_state": model.state_dict(),
                        "config": self.config.to_public_dict(),
                    },
                    indent=2,
                    sort_keys=True,
                )
                + "\n",
                encoding="utf-8",
            )
            return path
        if resolved is ExportBackend.PYTORCH:
            return self.export_pytorch(model, out)
        if resolved is ExportBackend.ONNX:
            return self.export_onnx(model, out, opset=opset)
        if resolved is ExportBackend.TORCHSCRIPT:
            return self.export_torchscript(model, out)
        raise ModelExportError(f"Unsupported export backend: {resolved}")

    def export_pytorch(self, model: Any, destination: Path | str) -> Path:
        from signverse.models.utils import require_torch

        torch = require_torch()
        out = ensure_path(destination)
        if out.suffix != ".pt":
            out = out.with_suffix(".pt")
        payload = {
            "model_state": model.state_dict(),
            "architecture": getattr(model, "architecture_name", "unknown"),
            "config": self.config.to_public_dict(),
            "backend": "torch",
        }
        torch.save(payload, out)
        return out

    def export_onnx(self, model: Any, destination: Path | str, *, opset: int = 17) -> Path:
        from signverse.models.utils import require_torch, resolve_device

        torch = require_torch()
        out = ensure_path(destination)
        if out.suffix != ".onnx":
            out = out.with_suffix(".onnx")
        device = resolve_device("cpu")
        model = model.to(device)
        model.eval()
        cfg = self.config.model
        dummy = torch.zeros(1, 8, cfg.input_size, device=device)
        lengths = torch.tensor([8], dtype=torch.long, device=device)
        try:
            torch.onnx.export(
                model,
                (dummy, lengths),
                str(out),
                input_names=["features", "lengths"],
                output_names=["logits"],
                dynamic_axes={
                    "features": {0: "batch", 1: "time"},
                    "lengths": {0: "batch"},
                    "logits": {0: "batch"},
                },
                opset_version=opset,
            )
        except Exception as exc:  # noqa: BLE001
            raise ModelExportError(
                f"ONNX export interface failed (install onnx if required): {exc}"
            ) from exc
        return out

    def export_torchscript(self, model: Any, destination: Path | str) -> Path:
        from signverse.models.utils import require_torch, resolve_device

        torch = require_torch()
        out = ensure_path(destination)
        if out.suffix not in {".pt", ".ts"}:
            out = out.with_suffix(".ts.pt")
        device = resolve_device("cpu")
        model = model.to(device)
        model.eval()
        cfg = self.config.model
        dummy = torch.zeros(1, 8, cfg.input_size, device=device)

        class _Wrapper(torch.nn.Module):  # type: ignore[name-defined]
            def __init__(self, inner: Any) -> None:
                super().__init__()
                self.inner = inner

            def forward(self, x: Any) -> Any:  # noqa: ANN401
                return self.inner(x, lengths=None)

        try:
            wrapped = _Wrapper(model)
            scripted = torch.jit.trace(wrapped, dummy)
            scripted.save(str(out))
        except Exception as exc:  # noqa: BLE001
            raise ModelExportError(f"TorchScript export interface failed: {exc}") from exc
        return out

    def export_from_checkpoint(
        self,
        checkpoint: Path | str,
        destination: Path | str,
        *,
        backend: ExportBackend | str = ExportBackend.PYTORCH,
    ) -> Path:
        path = Path(checkpoint)
        if path.suffix == ".json":
            from signverse.models.backends.pure_rnn import pure_load_checkpoint

            model = PureBaselineRNN(self.config.model, seed=self.config.seed)
            pure_load_checkpoint(path, model)
            return self.export(model, destination, backend=backend)

        from signverse.models.checkpoint import CheckpointManager
        from signverse.models.models.baseline_rnn import BaselineRNN
        from signverse.models.utils import resolve_device

        device = resolve_device("cpu")
        model = BaselineRNN(self.config.model).to(device)
        CheckpointManager(self.config.checkpoint_dir).load(
            checkpoint, model=model, map_location="cpu"
        )
        return self.export(model, destination, backend=backend)
