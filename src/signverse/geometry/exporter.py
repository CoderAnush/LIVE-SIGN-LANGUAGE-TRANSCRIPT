"""Export SkeletonGeometry without tensors."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from signverse.geometry.exceptions import GeometryExportError
from signverse.geometry.models.geometry import SkeletonGeometry
from signverse.geometry.types import ExportFormat
from signverse.geometry.utils import ensure_path


class GeometryExporter:
    def export(
        self,
        skeleton: SkeletonGeometry,
        destination: Path | str,
        *,
        fmt: ExportFormat | str = ExportFormat.JSON,
    ) -> Path:
        out = ensure_path(destination)
        resolved = ExportFormat(fmt) if not isinstance(fmt, ExportFormat) else fmt
        out.parent.mkdir(parents=True, exist_ok=True)
        if resolved is ExportFormat.JSON:
            return self.export_json(skeleton, out)
        if resolved is ExportFormat.CSV:
            return self.export_csv(skeleton, out)
        if resolved is ExportFormat.PARQUET:
            raise GeometryExportError(
                f"Parquet export is a Phase 5 interface stub only at {out}"
            )
        raise GeometryExportError(f"Unsupported format: {resolved}")

    def export_json(self, skeleton: SkeletonGeometry, destination: Path | str) -> Path:
        out = ensure_path(destination)
        with out.open("w", encoding="utf-8") as handle:
            json.dump(
                skeleton.model_dump(mode="json"),
                handle,
                indent=2,
                sort_keys=True,
                default=str,
            )
            handle.write("\n")
        return out

    def export_csv(self, skeleton: SkeletonGeometry, destination: Path | str) -> Path:
        out = ensure_path(destination)
        fieldnames = [
            "channel",
            "kind",
            "name",
            "side",
            "value",
            "dx",
            "dy",
            "dz",
            "degrees",
            "radians",
        ]
        with out.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for channel, hand in (
                ("left_hand", skeleton.left_hand),
                ("right_hand", skeleton.right_hand),
            ):
                for ang in hand.angles:
                    writer.writerow(
                        {
                            "channel": channel,
                            "kind": "angle",
                            "name": ang.name,
                            "side": ang.side or "",
                            "value": ang.degrees if ang.degrees is not None else "",
                            "dx": "",
                            "dy": "",
                            "dz": "",
                            "degrees": ang.degrees if ang.degrees is not None else "",
                            "radians": ang.radians if ang.radians is not None else "",
                        }
                    )
                for bone in hand.bones:
                    writer.writerow(
                        {
                            "channel": channel,
                            "kind": "bone",
                            "name": bone.name,
                            "side": bone.side or "",
                            "value": bone.length if bone.length is not None else "",
                            "dx": bone.dx,
                            "dy": bone.dy,
                            "dz": bone.dz,
                            "degrees": "",
                            "radians": "",
                        }
                    )
            for ang in skeleton.pose.angles:
                writer.writerow(
                    {
                        "channel": "pose",
                        "kind": "angle",
                        "name": ang.name,
                        "side": ang.side or "",
                        "value": ang.degrees if ang.degrees is not None else "",
                        "dx": "",
                        "dy": "",
                        "dz": "",
                        "degrees": ang.degrees if ang.degrees is not None else "",
                        "radians": ang.radians if ang.radians is not None else "",
                    }
                )
        return out
