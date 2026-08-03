"""Export canonical annotations (no tensors / preprocessing)."""

from __future__ import annotations

import csv
import json
from enum import StrEnum
from pathlib import Path
from typing import Any

from signverse.annotations.exceptions import AnnotationExportError
from signverse.annotations.models import AnnotationBundle
from signverse.annotations.utils import ensure_path


class ExportFormat(StrEnum):
    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"


class AnnotationExporter:
    """Serialize canonical :class:`AnnotationBundle` instances."""

    def export(
        self,
        bundle: AnnotationBundle,
        destination: Path | str,
        *,
        fmt: ExportFormat | str = ExportFormat.JSON,
    ) -> Path:
        out = ensure_path(destination)
        resolved = ExportFormat(fmt) if not isinstance(fmt, ExportFormat) else fmt
        out.parent.mkdir(parents=True, exist_ok=True)
        if resolved is ExportFormat.JSON:
            return self.export_json(bundle, out)
        if resolved is ExportFormat.CSV:
            return self.export_csv(bundle, out)
        if resolved is ExportFormat.PARQUET:
            return self.export_parquet(bundle, out)
        raise AnnotationExportError(f"Unsupported export format: {resolved}")

    def export_json(self, bundle: AnnotationBundle, destination: Path | str) -> Path:
        out = ensure_path(destination)
        payload = self.to_canonical_dict(bundle)
        with out.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True, default=str)
            handle.write("\n")
        return out

    def export_csv(self, bundle: AnnotationBundle, destination: Path | str) -> Path:
        """One row per video with flattened labels (canonical CSV view)."""
        out = ensure_path(destination)
        fieldnames = [
            "dataset_id",
            "video_id",
            "split",
            "signer_id",
            "glosses",
            "sentence_text",
            "schema_version",
            "dataset_version",
            "source",
        ]
        with out.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for video in bundle.videos:
                glosses = " ".join(g.gloss for g in video.glosses)
                texts = [s.text for s in video.sentences if s.text]
                writer.writerow(
                    {
                        "dataset_id": bundle.dataset.dataset_id,
                        "video_id": video.video_id,
                        "split": str(video.split),
                        "signer_id": video.signer.signer_id if video.signer else "",
                        "glosses": glosses,
                        "sentence_text": " | ".join(texts),
                        "schema_version": video.provenance.schema_version,
                        "dataset_version": video.provenance.version,
                        "source": video.provenance.source,
                    }
                )
        return out

    def export_parquet(self, bundle: AnnotationBundle, destination: Path | str) -> Path:
        """Parquet interface stub — explicit interface without tensorization.

        Phase 2 keeps the contract surface without adding a hard pyarrow dependency.
        Callers may implement a full backend in a later data pipeline phase.
        """
        del bundle  # interface preserves signature for future implementations
        out = ensure_path(destination)
        raise AnnotationExportError(
            f"Parquet export is a Phase 2 stub interface only; "
            f"use JSON/CSV or implement a pyarrow backend at {out}"
        )

    def to_canonical_dict(self, bundle: AnnotationBundle) -> dict[str, Any]:
        return bundle.model_dump(mode="json")
