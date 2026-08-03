"""Dataset management package (Phase 1) — no preprocessing or ML."""

from __future__ import annotations

from signverse.data.discovery import DatasetDiscovery
from signverse.data.download import DatasetDownloadManager
from signverse.data.license_manager import LicenseManager
from signverse.data.registry import DatasetRegistry
from signverse.data.schemas import DatasetManifest, VideoMetadata
from signverse.data.validator import DatasetValidator

__all__ = [
    "DatasetDiscovery",
    "DatasetDownloadManager",
    "DatasetManifest",
    "DatasetRegistry",
    "DatasetValidator",
    "LicenseManager",
    "VideoMetadata",
]
