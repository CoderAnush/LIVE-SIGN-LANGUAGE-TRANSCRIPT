"""Export TemporalSequence / SequenceBatch."""

from __future__ import annotations

import json
from pathlib import Path

from signverse.sequences.exceptions import SequenceExportError
from signverse.sequences.models.sequence import TemporalSequence
from signverse.sequences.models.sequence_batch import SequenceBatch
from signverse.sequences.types import ExportFormat
from signverse.sequences.utils import ensure_path


class SequenceExporter:
    def export(
        self,
        sequences: list[TemporalSequence] | TemporalSequence | SequenceBatch,
        destination: Path | str,
        *,
        fmt: ExportFormat | str = ExportFormat.JSON,
    ) -> Path:
        out = ensure_path(destination)
        resolved = ExportFormat(fmt) if not isinstance(fmt, ExportFormat) else fmt
        out.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(sequences, SequenceBatch):
            payload: object = sequences
        elif isinstance(sequences, TemporalSequence):
            payload = sequences
        else:
            payload = sequences
        if resolved is ExportFormat.JSON:
            return self.export_json(payload, out)
        if resolved is ExportFormat.NUMPY:
            seqs: list[TemporalSequence]
            if isinstance(payload, SequenceBatch):
                seqs = payload.sequences
            elif isinstance(payload, TemporalSequence):
                seqs = [payload]
            elif isinstance(payload, list):
                seqs = payload
            else:
                raise SequenceExportError("NumPy export requires sequences or batch")
            return self.export_numpy(seqs, out)
        if resolved is ExportFormat.PARQUET:
            raise SequenceExportError(f"Parquet export is a Phase 7 interface stub at {out}")
        raise SequenceExportError(f"Unsupported format: {resolved}")

    def export_json(self, payload: object, destination: Path | str) -> Path:
        out = ensure_path(destination)
        data: object
        if isinstance(payload, list):
            data = [s.model_dump(mode="json") for s in payload]
        elif isinstance(payload, (TemporalSequence, SequenceBatch)):
            data = payload.model_dump(mode="json")
        else:
            raise SequenceExportError("unsupported export payload")
        with out.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True, default=str)
            handle.write("\n")
        return out

    def export_numpy(
        self,
        sequences: list[TemporalSequence],
        destination: Path | str,
    ) -> Path:
        out = ensure_path(destination)
        try:
            import numpy as np  # type: ignore[import-not-found]
        except ImportError as exc:
            raise SequenceExportError(
                "NumPy not installed. Install numpy or use JSON export."
            ) from exc
        if not sequences:
            raise SequenceExportError("no sequences to export")
        max_t = max(s.length() for s in sequences)
        dim = sequences[0].feature_dim()
        arr = np.zeros((len(sequences), max_t, dim), dtype=float)
        masks = np.zeros((len(sequences), max_t), dtype=bool)
        for i, seq in enumerate(sequences):
            t = seq.length()
            arr[i, :t, :] = np.asarray(seq.values, dtype=float)
            if seq.padding_mask:
                masks[i, :t] = np.asarray(seq.padding_mask, dtype=bool)
            else:
                masks[i, : seq.true_length] = True
        npy = out if out.suffix == ".npy" else out.with_suffix(".npy")
        np.save(npy, arr)
        mask_path = Path(str(npy.with_suffix("")) + ".mask.npy")
        np.save(mask_path, masks)
        meta_path = Path(str(npy.with_suffix("")) + ".meta.json")
        meta_path.write_text(
            json.dumps(
                {
                    "sequence_ids": [s.sequence_id for s in sequences],
                    "feature_names": sequences[0].feature_names,
                    "true_lengths": [s.true_length for s in sequences],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return npy
