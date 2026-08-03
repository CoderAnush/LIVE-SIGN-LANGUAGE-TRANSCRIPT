"""Pure-Python single-layer baseline RNN + Adam (torch-free)."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from signverse.models.backends.pure_math import (
    add_mat_inplace,
    add_vec,
    add_vec_inplace,
    argmax,
    clip_global_norm,
    cross_entropy,
    matvec,
    outer,
    relu_grad_from_pre,
    relu_vec,
    softmax,
    tanh_grad,
    tanh_vec,
    xavier_matrix,
    xavier_vec,
    zeros,
    zeros_vec,
)
from signverse.models.config import BaselineRNNConfig, TrainConfig
from signverse.models.constants import BASELINE_RNN_NAME
from signverse.models.early_stopping import EarlyStopping
from signverse.models.exceptions import ModelCheckpointError
from signverse.models.metrics import ClassificationMetrics, compute_classification_metrics
from signverse.models.types import RNNActivation
from signverse.models.utils import ensure_path
from signverse.sequences.models.sequence import TemporalSequence


def _transpose(m: list[list[float]]) -> list[list[float]]:
    if not m:
        return []
    return [[m[r][c] for r in range(len(m))] for c in range(len(m[0]))]


@dataclass
class PureBatch:
    features: list[list[list[float]]]
    lengths: list[int]
    labels: list[int]


class PureBaselineRNN:
    """Vanilla unidirectional RNN classifier (pure Python, 1 layer)."""

    architecture_name = BASELINE_RNN_NAME

    def __init__(self, config: BaselineRNNConfig, *, seed: int = 0) -> None:
        if config.bidirectional:
            raise ValueError("Phase 8 BaselineRNN forbids bidirectional=True")
        self.config = config.model_copy(update={"num_layers": 1})
        self.rng = random.Random(seed)
        d, h, c = self.config.input_size, self.config.hidden_size, self.config.num_classes
        self.Wxh = xavier_matrix(h, d, self.rng)
        self.Whh = xavier_matrix(h, h, self.rng)
        self.bh = xavier_vec(h, self.rng)
        self.Why = xavier_matrix(c, h, self.rng)
        self.by = xavier_vec(c, self.rng)

    def state_dict(self) -> dict[str, Any]:
        return {
            "Wxh": self.Wxh,
            "Whh": self.Whh,
            "bh": self.bh,
            "Why": self.Why,
            "by": self.by,
            "config": self.config.model_dump(mode="json"),
        }

    def load_state_dict(self, state: dict[str, Any]) -> None:
        self.Wxh = state["Wxh"]
        self.Whh = state["Whh"]
        self.bh = state["bh"]
        self.Why = state["Why"]
        self.by = state["by"]

    def _act(self, pre: list[float]) -> list[float]:
        if self.config.nonlinearity is RNNActivation.RELU:
            return relu_vec(pre)
        return tanh_vec(pre)

    def _act_grad(self, pre: list[float], post: list[float]) -> list[float]:
        if self.config.nonlinearity is RNNActivation.RELU:
            return relu_grad_from_pre(pre)
        return tanh_grad(post)

    def forward_logits(self, x: list[list[float]], length: int | None = None) -> list[float]:
        t_len = length if length is not None else len(x)
        h = zeros_vec(self.config.hidden_size)
        for t in range(t_len):
            pre = add_vec(add_vec(matvec(self.Wxh, x[t]), matvec(self.Whh, h)), self.bh)
            h = self._act(pre)
        return add_vec(matvec(self.Why, h), self.by)

    def predict_class(self, x: list[list[float]], length: int | None = None) -> int:
        return argmax(self.forward_logits(x, length))

    def train_batch(
        self,
        batch: PureBatch,
        *,
        lr: float,
        weight_decay: float,
        grad_clip: float | None,
        label_smoothing: float,
        adam_state: dict[str, Any],
        betas: tuple[float, float] = (0.9, 0.999),
    ) -> float:
        h_dim = self.config.hidden_size
        d_in = self.config.input_size
        g_Wxh = zeros(h_dim, d_in)
        g_Whh = zeros(h_dim, h_dim)
        g_bh = zeros_vec(h_dim)
        g_Why = zeros(self.config.num_classes, h_dim)
        g_by = zeros_vec(self.config.num_classes)

        total_loss = 0.0
        bsz = len(batch.labels)
        for i in range(bsz):
            x = batch.features[i]
            length = batch.lengths[i]
            y = batch.labels[i]
            # forward tape
            hs = [zeros_vec(h_dim)]
            pres: list[list[float]] = []
            posts: list[list[float]] = []
            for t in range(length):
                pre = add_vec(add_vec(matvec(self.Wxh, x[t]), matvec(self.Whh, hs[-1])), self.bh)
                h = self._act(pre)
                pres.append(pre)
                posts.append(h)
                hs.append(h)
            h_last = hs[-1]
            logits = add_vec(matvec(self.Why, h_last), self.by)
            probs = softmax(logits)
            total_loss += cross_entropy(probs, y, smoothing=label_smoothing)
            # dlogits
            dlogits = list(probs)
            if label_smoothing <= 0:
                dlogits[y] -= 1.0
            else:
                n = len(probs)
                for k in range(n):
                    true = (1.0 - label_smoothing) if k == y else 0.0
                    true += label_smoothing / n
                    dlogits[k] -= true
            add_mat_inplace(g_Why, outer(dlogits, h_last))
            add_vec_inplace(g_by, dlogits)
            dh = matvec(_transpose(self.Why), dlogits)
            # BPTT
            for t in reversed(range(length)):
                grad_act = self._act_grad(pres[t], posts[t])
                dpre = [dh[j] * grad_act[j] for j in range(h_dim)]
                add_mat_inplace(g_Wxh, outer(dpre, x[t]))
                add_mat_inplace(g_Whh, outer(dpre, hs[t]))
                add_vec_inplace(g_bh, dpre)
                dh = matvec(_transpose(self.Whh), dpre)

        inv = 1.0 / bsz
        g_Wxh = [[v * inv for v in row] for row in g_Wxh]
        g_Whh = [[v * inv for v in row] for row in g_Whh]
        g_bh = [v * inv for v in g_bh]
        g_Why = [[v * inv for v in row] for row in g_Why]
        g_by = [v * inv for v in g_by]
        if weight_decay > 0:
            add_mat_inplace(g_Wxh, [[weight_decay * w for w in row] for row in self.Wxh])
            add_mat_inplace(g_Whh, [[weight_decay * w for w in row] for row in self.Whh])
            add_mat_inplace(g_Why, [[weight_decay * w for w in row] for row in self.Why])
        if grad_clip is not None:
            clip_global_norm([g_Wxh, g_Whh, g_Why], [g_bh, g_by], grad_clip)

        t = int(adam_state.get("t", 0)) + 1
        adam_state["t"] = t
        self._adam(self.Wxh, g_Wxh, "Wxh", adam_state, lr, betas, t)
        self._adam(self.Whh, g_Whh, "Whh", adam_state, lr, betas, t)
        self._adam(self.bh, g_bh, "bh", adam_state, lr, betas, t)
        self._adam(self.Why, g_Why, "Why", adam_state, lr, betas, t)
        self._adam(self.by, g_by, "by", adam_state, lr, betas, t)
        return total_loss * inv

    def _adam(
        self,
        param: Any,
        grad: Any,
        name: str,
        state: dict[str, Any],
        lr: float,
        betas: tuple[float, float],
        t: int,
    ) -> None:
        b1, b2 = betas
        eps = 1e-8
        if f"m_{name}" not in state:
            state[f"m_{name}"] = _zeros_like(grad)
            state[f"v_{name}"] = _zeros_like(grad)
        m = state[f"m_{name}"]
        v = state[f"v_{name}"]
        if isinstance(param[0], list):
            for i in range(len(param)):
                for j in range(len(param[i])):
                    m[i][j] = b1 * m[i][j] + (1 - b1) * grad[i][j]
                    v[i][j] = b2 * v[i][j] + (1 - b2) * (grad[i][j] ** 2)
                    mhat = m[i][j] / (1 - b1**t)
                    vhat = v[i][j] / (1 - b2**t)
                    param[i][j] -= lr * mhat / (math.sqrt(vhat) + eps)
        else:
            for i in range(len(param)):
                m[i] = b1 * m[i] + (1 - b1) * grad[i]
                v[i] = b2 * v[i] + (1 - b2) * (grad[i] ** 2)
                mhat = m[i] / (1 - b1**t)
                vhat = v[i] / (1 - b2**t)
                param[i] -= lr * mhat / (math.sqrt(vhat) + eps)


def _zeros_like(obj: Any) -> Any:
    if isinstance(obj[0], list):
        return [[0.0 for _ in row] for row in obj]
    return [0.0 for _ in obj]


def sequences_to_pure(
    sequences: list[TemporalSequence], labels: list[int]
) -> list[tuple[list[list[float]], int, int]]:
    rows: list[tuple[list[list[float]], int, int]] = []
    for seq, y in zip(sequences, labels, strict=True):
        length = seq.true_length if seq.true_length > 0 else len(seq.values)
        length = min(length, len(seq.values))
        rows.append(([list(row) for row in seq.values[:length]], length, int(y)))
    return rows


def pure_batches(
    data: list[tuple[list[list[float]], int, int]],
    batch_size: int,
    *,
    shuffle: bool,
    seed: int,
) -> list[PureBatch]:
    order = list(range(len(data)))
    if shuffle:
        random.Random(seed).shuffle(order)
    batches: list[PureBatch] = []
    for start in range(0, len(order), batch_size):
        idx = order[start : start + batch_size]
        batches.append(
            PureBatch(
                features=[data[i][0] for i in idx],
                lengths=[data[i][1] for i in idx],
                labels=[data[i][2] for i in idx],
            )
        )
    return batches


def pure_evaluate(
    model: PureBaselineRNN,
    sequences: list[TemporalSequence],
    labels: list[int],
) -> ClassificationMetrics:
    y_true: list[int] = []
    y_pred: list[int] = []
    total_loss = 0.0
    for seq, y in zip(sequences, labels, strict=True):
        length = seq.true_length if seq.true_length > 0 else len(seq.values)
        length = min(length, len(seq.values))
        logits = model.forward_logits(seq.values, length)
        probs = softmax(logits)
        total_loss += cross_entropy(probs, int(y))
        y_true.append(int(y))
        y_pred.append(argmax(probs))
    return compute_classification_metrics(
        y_true,
        y_pred,
        num_classes=model.config.num_classes,
        loss=total_loss / max(len(labels), 1),
    )


def pure_save_checkpoint(
    path: Path | str,
    model: PureBaselineRNN,
    *,
    epoch: int,
    metrics: dict[str, Any],
    config: dict[str, Any],
    adam_state: dict[str, Any] | None = None,
) -> Path:
    out = ensure_path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "backend": "pure",
        "epoch": epoch,
        "model_state": model.state_dict(),
        "metrics": metrics,
        "config": config,
        "architecture": BASELINE_RNN_NAME,
        "adam_state": adam_state or {},
    }
    out.write_text(json.dumps(payload) + "\n", encoding="utf-8")
    return out


def pure_load_checkpoint(path: Path | str, model: PureBaselineRNN) -> dict[str, Any]:
    out = ensure_path(path)
    if not out.is_file():
        raise ModelCheckpointError(f"Checkpoint not found: {out}")
    payload_raw: object = json.loads(out.read_text(encoding="utf-8"))
    if not isinstance(payload_raw, dict):
        raise ModelCheckpointError("Invalid checkpoint payload")
    payload: dict[str, Any] = payload_raw
    model.load_state_dict(payload["model_state"])
    return payload


def pure_fit(
    config: TrainConfig,
    train_sequences: list[TemporalSequence],
    train_labels: list[int],
    *,
    val_sequences: list[TemporalSequence] | None = None,
    val_labels: list[int] | None = None,
    resume_from: Path | str | None = None,
) -> dict[str, Any]:
    cfg = config
    if train_sequences:
        dim = train_sequences[0].feature_dim()
        if dim != cfg.model.input_size:
            cfg = cfg.model_copy(update={"model": cfg.model.model_copy(update={"input_size": dim})})
    model = PureBaselineRNN(cfg.model, seed=cfg.seed)
    adam_state: dict[str, Any] = {}
    start_epoch = 1
    best_acc = -1.0
    best_epoch = 0
    best_path: str | None = None
    latest_path: str | None = None
    ckpt_dir = ensure_path(cfg.checkpoint_dir)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    if resume_from is not None:
        payload = pure_load_checkpoint(resume_from, model)
        start_epoch = int(payload.get("epoch", 0)) + 1
        adam_state = payload.get("adam_state") or {}
        metrics = payload.get("metrics") or {}
        best_acc = float(metrics.get("val_accuracy", -1.0))
        best_epoch = int(payload.get("epoch", 0))
        if start_epoch > cfg.epochs:
            # allow at least one continued epoch when resuming past configured horizon
            cfg = cfg.model_copy(update={"epochs": start_epoch})

    train_data = sequences_to_pure(train_sequences, train_labels)
    stopper = EarlyStopping(
        cfg.early_stopping_patience,
        min_delta=cfg.early_stopping_min_delta,
        mode="max",
    )
    history: list[dict[str, Any]] = []
    stopped = False
    lr = cfg.optimizer.lr

    for epoch in range(start_epoch, cfg.epochs + 1):
        batches = pure_batches(train_data, cfg.batch_size, shuffle=True, seed=cfg.seed + epoch)
        running = 0.0
        n = 0
        for batch in batches:
            loss = model.train_batch(
                batch,
                lr=lr,
                weight_decay=cfg.optimizer.weight_decay,
                grad_clip=cfg.grad_clip,
                label_smoothing=cfg.loss.label_smoothing,
                adam_state=adam_state,
                betas=cfg.optimizer.betas,
            )
            running += loss
            n += 1
        train_metrics = pure_evaluate(model, train_sequences, train_labels)
        if val_sequences is not None and val_labels is not None:
            val_metrics = pure_evaluate(model, val_sequences, val_labels)
        else:
            val_metrics = train_metrics
        record = {
            "epoch": epoch,
            "train_loss": running / max(n, 1),
            "train_accuracy": train_metrics.accuracy,
            "val_loss": val_metrics.loss,
            "val_accuracy": val_metrics.accuracy,
            "val_f1": val_metrics.f1_macro,
            "lr": lr,
            "backend": "pure",
        }
        history.append(record)
        latest = pure_save_checkpoint(
            ckpt_dir / "latest.json",
            model,
            epoch=epoch,
            metrics=record,
            config=cfg.to_public_dict(),
            adam_state=adam_state,
        )
        latest_path = str(latest)
        if val_metrics.accuracy > best_acc:
            best_acc = val_metrics.accuracy
            best_epoch = epoch
            best = pure_save_checkpoint(
                ckpt_dir / "best.json",
                model,
                epoch=epoch,
                metrics=record,
                config=cfg.to_public_dict(),
                adam_state=adam_state,
            )
            best_path = str(best)
        if cfg.scheduler.name.value == "step" and epoch % cfg.scheduler.step_size == 0:
            lr *= cfg.scheduler.gamma
        if stopper.step(val_metrics.accuracy):
            stopped = True
            break

    return {
        "best_accuracy": max(best_acc, 0.0),
        "best_epoch": best_epoch,
        "history": history,
        "best_checkpoint": best_path,
        "latest_checkpoint": latest_path,
        "stopped_early": stopped,
        "backend": "pure",
    }
