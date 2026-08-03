"""Vanilla RNN sequence classifier baseline (Phase 8)."""

from __future__ import annotations

from typing import Any

from signverse.models.config import BaselineRNNConfig
from signverse.models.constants import BASELINE_RNN_NAME
from signverse.models.types import RNNActivation
from signverse.models.utils import require_torch


def build_baseline_rnn(config: BaselineRNNConfig | None = None, **kwargs: Any) -> Any:
    """Build a torch BaselineRNN (requires PyTorch)."""
    torch = require_torch()
    nn = torch.nn
    cfg = config or BaselineRNNConfig(**kwargs)
    if cfg.bidirectional:
        raise ValueError("Phase 8 BaselineRNN forbids bidirectional=True (use Phase 9+)")

    class BaselineRNNModule(nn.Module):  # type: ignore[name-defined]
        """Configurable vanilla RNN classifier for benchmarking only."""

        def __init__(self) -> None:
            super().__init__()
            self.config = cfg
            dropout = cfg.dropout if cfg.num_layers > 1 else 0.0
            self.rnn = nn.RNN(
                input_size=cfg.input_size,
                hidden_size=cfg.hidden_size,
                num_layers=cfg.num_layers,
                nonlinearity=cfg.nonlinearity.value
                if isinstance(cfg.nonlinearity, RNNActivation)
                else str(cfg.nonlinearity),
                batch_first=cfg.batch_first,
                dropout=dropout,
                bidirectional=False,
            )
            self.dropout = nn.Dropout(cfg.dropout)
            self.fc = nn.Linear(cfg.hidden_size, cfg.num_classes)

        @property
        def architecture_name(self) -> str:
            return BASELINE_RNN_NAME

        def forward(
            self,
            x: Any,
            lengths: Any | None = None,
            mask: Any | None = None,
        ) -> Any:
            if lengths is not None:
                lengths_cpu = lengths.detach().cpu().long()
                packed = nn.utils.rnn.pack_padded_sequence(
                    x,
                    lengths_cpu,
                    batch_first=self.config.batch_first,
                    enforce_sorted=False,
                )
                _, h_n = self.rnn(packed)
            else:
                _, h_n = self.rnn(x)
            hidden = self.dropout(h_n[-1])
            return self.fc(hidden)

        def count_parameters(self) -> int:
            return sum(p.numel() for p in self.parameters() if p.requires_grad)

    return BaselineRNNModule()


class BaselineRNN:
    """Factory proxy that requires torch and returns nn.Module instance."""

    def __new__(cls, config: BaselineRNNConfig | None = None, **kwargs: Any) -> Any:
        return build_baseline_rnn(config, **kwargs)
