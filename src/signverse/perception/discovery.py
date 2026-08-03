"""Discover available perception backends and configs."""

from __future__ import annotations

from importlib.util import find_spec
from pathlib import Path

from signverse.perception.config import PerceptionConfig
from signverse.perception.types import PerceptionBackendKind
from signverse.perception.utils import default_config_path


class PerceptionDiscovery:
    """Report what perception backends/configs are available at runtime."""

    def mediapipe_installed(self) -> bool:
        return find_spec("mediapipe") is not None

    def numpy_installed(self) -> bool:
        return find_spec("numpy") is not None

    def available_backends(self) -> list[str]:
        backends = [PerceptionBackendKind.SYNTHETIC.value]
        if self.mediapipe_installed():
            backends.extend(
                [
                    PerceptionBackendKind.MEDIAPIPE_HOLISTIC.value,
                    PerceptionBackendKind.MEDIAPIPE_HANDS.value,
                    PerceptionBackendKind.MEDIAPIPE_POSE.value,
                    PerceptionBackendKind.MEDIAPIPE_FACE.value,
                ]
            )
        return backends

    def config_path(self, repo_root: Path | None = None) -> Path:
        return default_config_path(repo_root)

    def describe(self, config: PerceptionConfig | None = None) -> dict[str, object]:
        cfg = config or PerceptionConfig.load_default()
        return {
            "mediapipe_installed": self.mediapipe_installed(),
            "numpy_installed": self.numpy_installed(),
            "available_backends": self.available_backends(),
            "default_backend": cfg.backend.value,
            "config": cfg.to_public_dict(),
            "config_path": str(self.config_path()),
        }
