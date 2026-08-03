"""Model / training enumerations."""

from __future__ import annotations

from enum import StrEnum


class OptimizerName(StrEnum):
    ADAM = "adam"
    ADAMW = "adamw"
    SGD = "sgd"
    RMSPROP = "rmsprop"


class SchedulerName(StrEnum):
    NONE = "none"
    STEP = "step"
    COSINE = "cosine"
    PLATEAU = "plateau"


class LossName(StrEnum):
    CROSS_ENTROPY = "cross_entropy"
    WEIGHTED_CROSS_ENTROPY = "weighted_cross_entropy"


class RNNActivation(StrEnum):
    TANH = "tanh"
    RELU = "relu"


class DevicePreference(StrEnum):
    AUTO = "auto"
    CPU = "cpu"
    CUDA = "cuda"


class ExportBackend(StrEnum):
    PYTORCH = "pytorch"
    ONNX = "onnx"
    TORCHSCRIPT = "torchscript"


class MetricName(StrEnum):
    ACCURACY = "accuracy"
    PRECISION = "precision"
    RECALL = "recall"
    F1 = "f1"
    LOSS = "loss"
