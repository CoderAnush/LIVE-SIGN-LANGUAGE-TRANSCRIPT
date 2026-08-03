"""Classification metrics (stdlib — no sklearn required)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ClassificationMetrics:
    accuracy: float = 0.0
    precision_macro: float = 0.0
    recall_macro: float = 0.0
    f1_macro: float = 0.0
    per_class_accuracy: list[float] = field(default_factory=list)
    confusion_matrix: list[list[int]] = field(default_factory=list)
    support: list[int] = field(default_factory=list)
    loss: float | None = None
    num_samples: int = 0

    def to_dict(self) -> dict[str, object]:
        return {
            "accuracy": self.accuracy,
            "precision_macro": self.precision_macro,
            "recall_macro": self.recall_macro,
            "f1_macro": self.f1_macro,
            "per_class_accuracy": self.per_class_accuracy,
            "confusion_matrix": self.confusion_matrix,
            "support": self.support,
            "loss": self.loss,
            "num_samples": self.num_samples,
        }


def confusion_matrix(y_true: list[int], y_pred: list[int], num_classes: int) -> list[list[int]]:
    matrix = [[0 for _ in range(num_classes)] for _ in range(num_classes)]
    for t, p in zip(y_true, y_pred, strict=True):
        if 0 <= t < num_classes and 0 <= p < num_classes:
            matrix[t][p] += 1
    return matrix


def compute_classification_metrics(
    y_true: list[int],
    y_pred: list[int],
    *,
    num_classes: int,
    loss: float | None = None,
) -> ClassificationMetrics:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred length mismatch")
    n = len(y_true)
    if n == 0:
        return ClassificationMetrics(num_samples=0, loss=loss)
    cm = confusion_matrix(y_true, y_pred, num_classes)
    correct = sum(1 for t, p in zip(y_true, y_pred, strict=True) if t == p)
    accuracy = correct / n
    support = [sum(cm[c]) for c in range(num_classes)]
    precisions: list[float] = []
    recalls: list[float] = []
    f1s: list[float] = []
    per_acc: list[float] = []
    for c in range(num_classes):
        tp = cm[c][c]
        fp = sum(cm[r][c] for r in range(num_classes)) - tp
        fn = support[c] - tp
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        precisions.append(prec)
        recalls.append(rec)
        f1s.append(f1)
        per_acc.append(tp / support[c] if support[c] > 0 else 0.0)
    return ClassificationMetrics(
        accuracy=accuracy,
        precision_macro=sum(precisions) / num_classes,
        recall_macro=sum(recalls) / num_classes,
        f1_macro=sum(f1s) / num_classes,
        per_class_accuracy=per_acc,
        confusion_matrix=cm,
        support=support,
        loss=loss,
        num_samples=n,
    )
