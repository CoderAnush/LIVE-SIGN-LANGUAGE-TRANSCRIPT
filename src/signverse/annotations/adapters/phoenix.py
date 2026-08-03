"""RWTH-PHOENIX-Weather-2014T corpus CSV → canonical annotations."""

from __future__ import annotations

from pathlib import Path

from signverse.annotations.adapters.base import AnnotationAdapter
from signverse.annotations.exceptions import AnnotationAdapterError
from signverse.annotations.models import (
    AnnotationBundle,
    GlossAnnotation,
    SentenceAnnotation,
    SignerMetadata,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.utils import optional_float, optional_str


class PhoenixAdapter(AnnotationAdapter):
    """Adapter for PHOENIX-2014T style corpus CSVs (pipe-separated)."""

    dataset_id = "phoenix"
    dataset_version = "0.1.0"
    display_name = "RWTH-PHOENIX-Weather-2014T"
    languages = ["dgs"]

    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        return [
            raw_root / "annotations" / "manual" / "PHOENIX-2014-T.train.corpus.csv",
            raw_root / "annotations" / "manual" / "PHOENIX-2014-T.dev.corpus.csv",
            raw_root / "annotations" / "manual" / "PHOENIX-2014-T.test.corpus.csv",
            raw_root / "PHOENIX-2014-T.train.corpus.csv",
            raw_root / "corpus.csv",
        ]

    def load_from_path(self, path: Path) -> AnnotationBundle:
        # Support directory of split CSVs
        if path.is_dir():
            videos: list[VideoAnnotation] = []
            signers: dict[str, SignerMetadata] = {}
            for csv_path in sorted(path.glob("*.csv")):
                bundle = self._load_csv(csv_path, signers=signers)
                videos.extend(bundle.videos)
                for s in bundle.signers:
                    signers[s.signer_id] = s
            dataset = self.build_dataset_metadata(videos, source=str(path))
            return AnnotationBundle(dataset=dataset, videos=videos, signers=list(signers.values()))
        if not path.is_file():
            raise AnnotationAdapterError(f"PHOENIX annotation path not found: {path}")
        signers_map: dict[str, SignerMetadata] = {}
        bundle = self._load_csv(path, signers=signers_map)
        return bundle

    def _load_csv(
        self,
        path: Path,
        *,
        signers: dict[str, SignerMetadata],
    ) -> AnnotationBundle:
        rows = self.parser.parse_csv(path, delimiter="|")
        if not rows:
            # try comma
            rows = self.parser.parse_csv(path, delimiter=",")
        videos: list[VideoAnnotation] = []
        source = str(path)
        split_guess = self._split_from_name(path.name)
        for idx, row in enumerate(rows):
            video_id = (
                optional_str(row.get("name"))
                or optional_str(row.get("id"))
                or optional_str(row.get("video"))
                or f"{path.stem}-{idx}"
            )
            speaker = optional_str(row.get("speaker")) or optional_str(row.get("signer"))
            signer_meta: SignerMetadata | None = None
            if speaker:
                if speaker not in signers:
                    signers[speaker] = SignerMetadata(
                        signer_id=speaker,
                        provenance=self.provenance(source),
                    )
                signer_meta = signers[speaker]
            orth = optional_str(row.get("orth")) or optional_str(row.get("gloss"))
            translation = optional_str(row.get("translation")) or optional_str(row.get("text"))
            start = optional_float(row.get("start"))
            end = optional_float(row.get("end"))
            prov = self.provenance(source)
            video_meta = VideoMetadata(
                video_id=video_id,
                provenance=prov,
                uri=optional_str(row.get("video")),
                language="dgs",
                attributes={k: v for k, v in row.items() if v},
            )
            glosses = []
            if orth:
                # orth may be space-separated glosses
                tokens = [t for t in orth.split() if t]
                for order, token in enumerate(tokens):
                    glosses.append(
                        GlossAnnotation(
                            gloss_id=f"{video_id}:g{order}",
                            provenance=prov,
                            gloss=token,
                            order=order,
                            start_sec=start,
                            end_sec=end,
                        )
                    )
            sentences = []
            if translation or orth:
                sentences.append(
                    SentenceAnnotation(
                        sentence_id=f"{video_id}:sent0",
                        provenance=prov,
                        text=translation,
                        gloss_sequence=[g.gloss for g in glosses],
                        language="de" if translation else "dgs",
                        start_sec=start,
                        end_sec=end,
                    )
                )
            videos.append(
                VideoAnnotation(
                    video_id=video_id,
                    provenance=prov,
                    video=video_meta,
                    split=optional_str(row.get("split")) or split_guess,
                    signer=signer_meta,
                    glosses=glosses,
                    sentences=sentences,
                    attributes={"native_format": "phoenix_csv"},
                )
            )
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(
            dataset=dataset,
            videos=videos,
            signers=list(signers.values()),
        )

    def _split_from_name(self, name: str) -> str:
        lower = name.lower()
        if "train" in lower:
            return "train"
        if "dev" in lower or "val" in lower:
            return "dev"
        if "test" in lower:
            return "test"
        return "unknown"
