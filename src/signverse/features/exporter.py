"""Export FrameFeatures without building sequences."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from signverse.features.exceptions import FeatureExportError
from signverse.features.models.frame_features import FrameFeatures
from signverse.features.types import ExportFormat
from signverse.features.utils import ensure_path


class FeatureExporter:
    def export(
        self,
        features: FrameFeatures,
        destination: Path | str,
        *,
        fmt: ExportFormat | str = ExportFormat.JSON,
    ) -> Path:
        out = ensure_path(destination)
        resolved = ExportFormat(fmt) if not isinstance(fmt, ExportFormat) else fmt
        out.parent.mkdir(parents=True, exist_ok=True)
        if resolved is ExportFormat.JSON:
            return self.export_json(features, out)
        if resolved is ExportFormat.CSV:
            return self.export_csv(features, out)
        if resolved is ExportFormat.NUMPY:
            return self.export_numpy(features, out)
        if resolved is ExportFormat.PARQUET:
            raise FeatureExportError(f"Parquet export is a Phase 6 interface stub at {out}")
        raise FeatureExportError(f"Unsupported format: {resolved}")

    def export_json(self, features: FrameFeatures, destination: Path | str) -> Path:
        out = ensure_path(destination)
        with out.open("w", encoding="utf-8") as handle:
            json.dump(
                features.model_dump(mode="json"),
                handle,
                indent=2,
                sort_keys=True,
                default=str,
            )
            handle.write("\n")
        return out

    def export_csv(self, features: FrameFeatures, destination: Path | str) -> Path:
        out = ensure_path(destination)
        with out.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["name", "value"])
            for name, value in zip(features.vector.names, features.vector.values, strict=True):
                writer.writerow([name, value])
        return out

    def export_numpy(self, features: FrameFeatures, destination: Path | str) -> Path:
        out = ensure_path(destination)
        try:
            import numpy as np  # type: ignore[import-not-found]
        except ImportError as exc:
            raise FeatureExportError(
                "NumPy not installed. Install numpy or use JSON/CSV export."
            ) from exc
        arr = np.asarray(features.vector.values, dtype=float)
        # Save values + sidecar names text for reconstructability
        np.save(out if out.suffix == ".npy" else out.with_suffix(".npy"), arr)
        names_path = Path(str(out.with_suffix("")) + ".names.txt")
        names_path.write_text("\n".join(features.vector.names) + "\n", encoding="utf-8")
        return out if out.suffix == ".npy" else out.with_suffix(".npy")
