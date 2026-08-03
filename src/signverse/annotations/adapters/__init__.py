"""Built-in annotation adapters."""

from __future__ import annotations

from signverse.annotations.adapters.autsl import AutslAdapter
from signverse.annotations.adapters.base import AnnotationAdapter
from signverse.annotations.adapters.include import IncludeAdapter
from signverse.annotations.adapters.lsat import LsatAdapter
from signverse.annotations.adapters.phoenix import PhoenixAdapter
from signverse.annotations.adapters.wlasl import WlaslAdapter

__all__ = [
    "AnnotationAdapter",
    "AutslAdapter",
    "IncludeAdapter",
    "LsatAdapter",
    "PhoenixAdapter",
    "WlaslAdapter",
    "builtin_adapters",
]


def builtin_adapters() -> list[AnnotationAdapter]:
    """Instantiate default adapters for core corpora."""
    return [
        WlaslAdapter(),
        PhoenixAdapter(),
        IncludeAdapter(),
        AutslAdapter(),
        LsatAdapter(),
    ]
