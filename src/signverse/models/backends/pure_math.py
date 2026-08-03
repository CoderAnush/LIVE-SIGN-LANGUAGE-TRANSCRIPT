"""Tiny pure-Python linear algebra for torch-free baseline training."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence


def zeros(rows: int, cols: int) -> list[list[float]]:
    return [[0.0] * cols for _ in range(rows)]


def zeros_vec(n: int) -> list[float]:
    return [0.0] * n


def xavier_matrix(rows: int, cols: int, rng: random.Random) -> list[list[float]]:
    limit = math.sqrt(6.0 / (rows + cols))
    return [[rng.uniform(-limit, limit) for _ in range(cols)] for _ in range(rows)]


def xavier_vec(n: int, rng: random.Random) -> list[float]:
    limit = math.sqrt(6.0 / max(n, 1))
    return [rng.uniform(-limit, limit) for _ in range(n)]


def matvec(a: list[list[float]], x: list[float]) -> list[float]:
    return [sum(aij * xj for aij, xj in zip(row, x, strict=True)) for row in a]


def add_vec(a: list[float], b: list[float]) -> list[float]:
    return [x + y for x, y in zip(a, b, strict=True)]


def scale_vec(a: list[float], s: float) -> list[float]:
    return [x * s for x in a]


def tanh_vec(a: list[float]) -> list[float]:
    return [math.tanh(x) for x in a]


def tanh_grad(y: list[float]) -> list[float]:
    return [1.0 - yi * yi for yi in y]


def relu_vec(a: list[float]) -> list[float]:
    return [x if x > 0 else 0.0 for x in a]


def relu_grad_from_pre(a: list[float]) -> list[float]:
    return [1.0 if x > 0 else 0.0 for x in a]


def outer(a: list[float], b: list[float]) -> list[list[float]]:
    return [[ai * bj for bj in b] for ai in a]


def add_mat_inplace(target: list[list[float]], other: list[list[float]]) -> None:
    for i, row in enumerate(other):
        for j, v in enumerate(row):
            target[i][j] += v


def add_vec_inplace(target: list[float], other: list[float]) -> None:
    for i, v in enumerate(other):
        target[i] += v


def clip_global_norm(
    mat_grads: Sequence[list[list[float]]],
    vec_grads: Sequence[list[float]],
    max_norm: float,
) -> None:
    if max_norm <= 0:
        return
    total = 0.0
    for mat in mat_grads:
        for row in mat:
            for v in row:
                total += v * v
    for vec in vec_grads:
        for v in vec:
            total += v * v
    norm = math.sqrt(total) + 1e-12
    if norm <= max_norm:
        return
    scale = max_norm / norm
    for mat in mat_grads:
        for row in mat:
            for j in range(len(row)):
                row[j] *= scale
    for vec in vec_grads:
        for j in range(len(vec)):
            vec[j] *= scale


def softmax(logits: list[float]) -> list[float]:
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps) + 1e-12
    return [e / s for e in exps]


def cross_entropy(probs: list[float], target: int, *, smoothing: float = 0.0) -> float:
    n = len(probs)
    if smoothing <= 0:
        return -math.log(max(probs[target], 1e-12))
    loss = 0.0
    for i, p in enumerate(probs):
        true = (1.0 - smoothing) if i == target else 0.0
        true += smoothing / n
        loss -= true * math.log(max(p, 1e-12))
    return loss


def argmax(values: list[float]) -> int:
    best_i = 0
    best_v = values[0]
    for i, v in enumerate(values[1:], start=1):
        if v > best_v:
            best_v = v
            best_i = i
    return best_i
