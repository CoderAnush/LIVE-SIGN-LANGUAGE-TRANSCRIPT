"""Export canonical landmark results — no tensors / feature vectors."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from signverse.perception.exceptions import PerceptionExportError
from signverse.perception.models.extraction_result import ExtractionResult
from signverse.perception.types import ExportFormat
from signverse.perception.utils import ensure_path


class LandmarkExporter:
    def export(
        self,
        result: ExtractionResult,
        destination: Path | str,
        *,
        fmt: ExportFormat | str = ExportFormat.JSON,
    ) -> Path:
        out = ensure_path(destination)
        resolved = ExportFormat(fmt) if not isinstance(fmt, ExportFormat) else fmt
        out.parent.mkdir(parents=True, exist_ok=True)
        if resolved is ExportFormat.JSON:
            return self.export_json(result, out)
        if resolved is ExportFormat.CSV:
            return self.export_csv(result, out)
        if resolved is ExportFormat.PARQUET:
            return self.export_parquet(result, out)
        raise PerceptionExportError(f"Unsupported format: {resolved}")

    def export_json(self, result: ExtractionResult, destination: Path | str) -> Path:
        out = ensure_path(destination)
        with out.open("w", encoding="utf-8") as handle:
            json.dump(result.model_dump(mode="json"), handle, indent=2, sort_keys=True, default=str)
            handle.write("\n")
        return out

    def export_csv(self, result: ExtractionResult, destination: Path | str) -> Path:
        """Flatten one row per landmark point (canonical tables only)."""
        out = ensure_path(destination)
        fieldnames = [
            "video_id",
            "frame_index",
            "channel",
            "landmark_index",
            "x",
            "y",
            "z",
            "visibility",
            "presence",
            "backend",
        ]
        with out.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for frame in result.frames:
                base: dict[str, Any] = {
                    "video_id": result.video_id or frame.frame.video_id or "",
                    "frame_index": frame.frame.frame_index,
                    "backend": result.backend,
                }
                for channel, hand_or_channel in (
                    ("pose", frame.landmarks.pose.landmarks),
                    ("face", frame.landmarks.face.landmarks),
                    ("left_hand", frame.landmarks.left_hand.landmarks),
                    ("right_hand", frame.landmarks.right_hand.landmarks),
                ):
                    for lm in hand_or_channel.landmarks:
                        writer.writerow(
                            {
                                **base,
                                "channel": channel,
                                "landmark_index": lm.index,
                                "x": lm.x,
                                "y": lm.y,
                                "z": lm.z,
                                "visibility": lm.visibility if lm.visibility is not None else "",
                                "presence": lm.presence if lm.presence is not None else "",
                            }
                        )
        return out

    def export_parquet(self, result: ExtractionResult, destination: Path | str) -> Path:
        del result
        out = ensure_path(destination)
        raise PerceptionExportError(
            f"Parquet export is a Phase 4 interface stub only; "
            f"use JSON/CSV or implement a pyarrow backend at {out}"
        )
