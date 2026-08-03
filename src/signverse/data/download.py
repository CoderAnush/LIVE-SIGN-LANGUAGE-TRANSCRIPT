"""Dataset download framework — explicit invocation only, never runs on import."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from signverse.data.errors import DatasetError, DatasetNotFoundError
from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.validator import sha256_file

ProgressCallback = Callable[[int, int | None], None]


@dataclass(frozen=True, slots=True)
class DownloadResult:
    dataset_id: str
    url: str
    destination: Path
    bytes_written: int
    resumed: bool
    sha256: str | None
    checksum_ok: bool | None
    attempts: int


@dataclass(frozen=True, slots=True)
class DownloadManagerConfig:
    max_retries: int = 3
    retry_backoff_seconds: float = 1.5
    chunk_size: int = 1024 * 256
    user_agent: str = "SignVerseAI-DatasetDownloadManager/1.0"
    timeout_seconds: float = 60.0


class DatasetDownloadManager:
    """HTTP download helper with resume, retries, checksum, and local caching.

    Does **not** automatically download datasets on construction or import.
    Callers must invoke :meth:`download` explicitly.
    """

    def __init__(
        self,
        registry: DatasetRegistry | None = None,
        paths: DataPaths | None = None,
        config: DownloadManagerConfig | None = None,
    ) -> None:
        self.paths = paths or DataPaths()
        self.registry = registry or DatasetRegistry(paths=self.paths)
        self.config = config or DownloadManagerConfig()
        self.paths.downloads_dir.mkdir(parents=True, exist_ok=True)
        self.paths.cache_dir.mkdir(parents=True, exist_ok=True)

    def resolve_url(self, dataset_id: str, url: str | None = None) -> str:
        if url:
            return url
        if not self.registry.is_registered(dataset_id):
            raise DatasetNotFoundError(dataset_id)
        resolved = self.registry.get_config(dataset_id).dataset.source.download_url
        if not resolved:
            raise DatasetError(
                f"No download_url configured for dataset {dataset_id}",
                code="dataset_download_url_missing",
            )
        return resolved

    def destination_for(self, dataset_id: str, *, filename: str | None = None) -> Path:
        name = filename or f"{dataset_id}.download"
        return self.paths.downloads_dir / name

    def download(
        self,
        dataset_id: str,
        *,
        url: str | None = None,
        destination: Path | str | None = None,
        expected_sha256: str | None = None,
        progress: ProgressCallback | None = None,
        force: bool = False,
    ) -> DownloadResult:
        """Download a remote resource for *dataset_id* into the downloads staging area."""
        resolved_url = self.resolve_url(dataset_id, url)
        dest = Path(destination) if destination else self.destination_for(dataset_id)
        dest.parent.mkdir(parents=True, exist_ok=True)

        expected = expected_sha256
        if expected is None and self.registry.is_registered(dataset_id):
            expected = self.registry.get_config(dataset_id).integrity.archive_sha256

        if dest.is_file() and not force:
            existing_digest = sha256_file(dest)
            if expected and existing_digest.lower() == expected.lower():
                return DownloadResult(
                    dataset_id=dataset_id,
                    url=resolved_url,
                    destination=dest,
                    bytes_written=dest.stat().st_size,
                    resumed=False,
                    sha256=existing_digest,
                    checksum_ok=True,
                    attempts=0,
                )

        attempts = 0
        last_error: Exception | None = None
        resumed = False
        written = 0

        while attempts < self.config.max_retries:
            attempts += 1
            try:
                written, resumed = self._download_once(
                    resolved_url,
                    dest,
                    progress=progress,
                )
                last_error = None
                break
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_error = exc
                if attempts >= self.config.max_retries:
                    break
                time.sleep(self.config.retry_backoff_seconds * attempts)

        if last_error is not None:
            raise DatasetError(
                f"Download failed for {dataset_id} after {attempts} attempt(s): {last_error}",
                code="dataset_download_failed",
            ) from last_error

        final_digest: str | None = sha256_file(dest) if dest.is_file() else None
        checksum_ok: bool | None
        if expected is None or final_digest is None:
            checksum_ok = None
        else:
            checksum_ok = final_digest.lower() == expected.lower()
            if not checksum_ok:
                raise DatasetError(
                    f"Checksum mismatch for {dataset_id}: expected {expected}, got {final_digest}",
                    code="dataset_checksum_mismatch",
                )

        self._write_cache_record(dataset_id, dest, final_digest)

        return DownloadResult(
            dataset_id=dataset_id,
            url=resolved_url,
            destination=dest,
            bytes_written=written,
            resumed=resumed,
            sha256=final_digest,
            checksum_ok=checksum_ok,
            attempts=attempts,
        )

    def _write_cache_record(self, dataset_id: str, dest: Path, digest: str | None) -> None:
        record = self.paths.cache_dir / f"{dataset_id}.download.json"
        payload = {
            "dataset_id": dataset_id,
            "path": str(dest),
            "sha256": digest,
            "size": dest.stat().st_size if dest.is_file() else 0,
        }
        record.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def _download_once(
        self,
        url: str,
        dest: Path,
        *,
        progress: ProgressCallback | None,
    ) -> tuple[int, bool]:
        existing = dest.stat().st_size if dest.is_file() else 0
        resumed = existing > 0
        headers = {"User-Agent": self.config.user_agent}
        if resumed:
            headers["Range"] = f"bytes={existing}-"

        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout_seconds) as response:
                total_header = response.headers.get("Content-Length")
                total: int | None
                if total_header is not None:
                    try:
                        content_len = int(total_header)
                        total = content_len + (existing if resumed else 0)
                    except ValueError:
                        total = None
                else:
                    total = None

                mode = "ab" if resumed else "wb"
                status = getattr(response, "status", 200)
                if resumed and status == 200:
                    mode = "wb"
                    existing = 0
                    resumed = False

                written = existing
                with dest.open(mode) as handle:
                    while True:
                        chunk = response.read(self.config.chunk_size)
                        if not chunk:
                            break
                        handle.write(chunk)
                        written += len(chunk)
                        if progress is not None:
                            progress(written, total)
                return written, resumed
        except urllib.error.HTTPError as exc:
            if resumed and exc.code == 416:
                return existing, True
            raise
