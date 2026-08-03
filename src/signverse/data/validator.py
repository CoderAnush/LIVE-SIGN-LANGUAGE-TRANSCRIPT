"""Dataset validation without preprocessing or media decoding."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from signverse.data.paths import DataPaths
from signverse.data.registry import DatasetRegistry
from signverse.data.schemas import (
    DatasetConfig,
    ValidationIssue,
    ValidationReport,
    ValidationStatus,
)


class DatasetValidator:
    """Validate on-disk structure, annotations, checksums, and duplicates."""

    def __init__(
        self,
        registry: DatasetRegistry | None = None,
        paths: DataPaths | None = None,
    ) -> None:
        self._registry = registry or DatasetRegistry(paths=paths)
        self._paths = self._registry.paths

    def validate(self, dataset_id: str) -> ValidationReport:
        config = self._registry.get_config(dataset_id)
        raw_root = self._registry.locate(dataset_id)
        issues: list[ValidationIssue] = []
        missing_files: list[str] = []
        missing_dirs: list[str] = []
        duplicates: list[str] = []
        checksum_ok: bool | None = None

        raw_exists = raw_root.is_dir()
        if config.validation.require_raw_root and not raw_exists:
            issues.append(
                ValidationIssue(
                    severity="error",
                    code="raw_root_missing",
                    message=f"Raw dataset directory does not exist: {raw_root}",
                    path=str(raw_root),
                )
            )

        if raw_exists:
            if config.validation.require_all_expected_directories:
                for rel in config.layout.expected_directories:
                    target = raw_root / rel
                    if not target.is_dir():
                        missing_dirs.append(rel)
                        issues.append(
                            ValidationIssue(
                                severity="error",
                                code="directory_missing",
                                message=f"Expected directory missing: {rel}",
                                path=str(target),
                            )
                        )

            files_to_check: list[str] = []
            if config.validation.require_all_expected_files:
                files_to_check.extend(config.layout.expected_files)
            if config.validation.require_annotation_files:
                files_to_check.extend(config.layout.annotation_files)

            for rel in files_to_check:
                target = raw_root / rel
                if not target.is_file():
                    missing_files.append(rel)
                    issues.append(
                        ValidationIssue(
                            severity="error",
                            code="file_missing",
                            message=f"Expected file missing: {rel}",
                            path=str(target),
                        )
                    )

            if config.validation.detect_duplicate_filenames:
                duplicates = self._find_duplicate_filenames(
                    raw_root,
                    limit=config.validation.max_duplicate_report,
                )
                for name in duplicates:
                    issues.append(
                        ValidationIssue(
                            severity="warning",
                            code="duplicate_filename",
                            message=f"Duplicate filename across tree: {name}",
                            path=name,
                        )
                    )

            checksum_ok = self._verify_checksums(config, raw_root, issues)

            if self._only_placeholder_content(raw_root):
                issues.append(
                    ValidationIssue(
                        severity="info",
                        code="placeholder_only",
                        message=(
                            "Raw root contains only documentation placeholders "
                            "(no dataset payload)"
                        ),
                        path=str(raw_root),
                    )
                )
        else:
            checksum_ok = None

        status = self._derive_status(
            raw_exists=raw_exists,
            issues=issues,
            config=config,
        )

        return ValidationReport(
            dataset_id=dataset_id,
            status=status,
            raw_root=str(raw_root),
            checked_at=datetime.now(UTC),
            issues=issues,
            missing_files=missing_files,
            missing_directories=missing_dirs,
            duplicate_filenames=duplicates,
            checksum_ok=checksum_ok,
        )

    def _derive_status(
        self,
        *,
        raw_exists: bool,
        issues: list[ValidationIssue],
        config: DatasetConfig,
    ) -> ValidationStatus:
        errors = [i for i in issues if i.severity == "error"]
        raw_root = self._paths.raw_dataset_dir(config.layout.raw_subdir)
        if not raw_exists:
            return ValidationStatus.NOT_PRESENT
        placeholder = self._only_placeholder_content(raw_root)
        if placeholder and errors:
            # Expected payload missing on empty scaffolding — not an install failure.
            return ValidationStatus.NOT_PRESENT
        if placeholder and not errors:
            return ValidationStatus.NOT_PRESENT
        if errors:
            return ValidationStatus.INVALID
        return ValidationStatus.VALID

    def _only_placeholder_content(self, raw_root: Path) -> bool:
        if not raw_root.is_dir():
            return True
        entries = [p for p in raw_root.rglob("*") if p.is_file()]
        if not entries:
            return True
        return all(p.name.upper() == "README.MD" or p.name == "README.md" for p in entries)

    def _find_duplicate_filenames(self, root: Path, *, limit: int) -> list[str]:
        index: dict[str, list[str]] = defaultdict(list)
        for path in root.rglob("*"):
            if path.is_file():
                if path.name in {"README.md", ".gitkeep"}:
                    continue
                index[path.name].append(str(path.relative_to(root)))
        duplicates: list[str] = []
        for name, paths in sorted(index.items()):
            if len(paths) > 1:
                duplicates.append(f"{name} -> {paths}")
                if len(duplicates) >= limit:
                    break
        return duplicates

    def _verify_checksums(
        self,
        config: DatasetConfig,
        raw_root: Path,
        issues: list[ValidationIssue],
    ) -> bool | None:
        expected_ann = config.integrity.annotation_sha256
        if not expected_ann:
            return None
        # Verify first existing annotation file if checksum registered
        for rel in config.layout.annotation_files:
            path = raw_root / rel
            if path.is_file():
                digest = sha256_file(path)
                if digest.lower() != expected_ann.lower():
                    issues.append(
                        ValidationIssue(
                            severity="error",
                            code="checksum_mismatch",
                            message=f"Annotation checksum mismatch for {rel}",
                            path=str(path),
                        )
                    )
                    return False
                return True
        issues.append(
            ValidationIssue(
                severity="error",
                code="checksum_target_missing",
                message="Annotation checksum configured but no annotation file present",
                path=str(raw_root),
            )
        )
        return False


def sha256_file(path: Path, *, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()
