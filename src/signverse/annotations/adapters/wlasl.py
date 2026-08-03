"""WLASL native JSON → canonical annotations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from signverse.annotations.adapters.base import AnnotationAdapter
from signverse.annotations.exceptions import AnnotationAdapterError
from signverse.annotations.models import (
    AnnotationBundle,
    GlossAnnotation,
    SignerMetadata,
    VideoAnnotation,
    VideoMetadata,
)
from signverse.annotations.utils import optional_int, optional_str


class WlaslAdapter(AnnotationAdapter):
    """Adapter for WLASL JSON releases (gloss → instances list)."""

    dataset_id = "wlasl"
    dataset_version = "0.1.0"
    display_name = "WLASL"
    languages = ["asl"]

    def default_annotation_paths(self, raw_root: Path) -> list[Path]:
        return [
            raw_root / "wlasl_v0.3.json",
            raw_root / "WLASL_v0.3.json",
            raw_root / "annotations" / "wlasl_v0.3.json",
            raw_root / "nslt_100.json",
            raw_root / "nslt_300.json",
            raw_root / "nslt_1000.json",
            raw_root / "nslt_2000.json",
        ]

    def load_from_path(self, path: Path) -> AnnotationBundle:
        raw = self.parser.parse_json(path)
        if not isinstance(raw, list):
            raise AnnotationAdapterError(
                f"WLASL root must be a JSON list of gloss objects: {path}"
            )
        videos: list[VideoAnnotation] = []
        signers: dict[str, SignerMetadata] = {}
        source = str(path)
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            gloss = optional_str(entry.get("gloss")) or optional_str(entry.get("label"))
            if not gloss:
                continue
            instances = entry.get("instances") or entry.get("videos") or []
            if not isinstance(instances, list):
                continue
            for inst in instances:
                if not isinstance(inst, dict):
                    continue
                video = self._instance_to_video(gloss, inst, source=source, signers=signers)
                if video is not None:
                    videos.append(video)
        dataset = self.build_dataset_metadata(videos, source=source)
        return AnnotationBundle(
            dataset=dataset,
            videos=videos,
            signers=list(signers.values()),
        )

    def _instance_to_video(
        self,
        gloss: str,
        inst: dict[str, Any],
        *,
        source: str,
        signers: dict[str, SignerMetadata],
    ) -> VideoAnnotation | None:
        video_id = (
            optional_str(inst.get("video_id"))
            or optional_str(inst.get("videoId"))
            or optional_str(inst.get("id"))
        )
        if not video_id:
            return None
        split = (
            optional_str(inst.get("split"))
            or optional_str(inst.get("subset"))
            or "unknown"
        )
        signer_raw = inst.get("signer_id")
        if signer_raw is None:
            signer_raw = inst.get("signer")
        signer_id = optional_str(signer_raw)
        signer_meta: SignerMetadata | None = None
        if signer_id:
            if signer_id not in signers:
                signers[signer_id] = SignerMetadata(
                    signer_id=signer_id,
                    provenance=self.provenance(source),
                )
            signer_meta = signers[signer_id]

        prov = self.provenance(source)
        video_meta = VideoMetadata(
            video_id=video_id,
            provenance=prov,
            uri=optional_str(inst.get("url")) or optional_str(inst.get("video_path")),
            fps=None,
            frame_count=optional_int(inst.get("frame_end"))  # not always meaningful
            if inst.get("frame_end") is not None and inst.get("frame_start") is None
            else None,
            language="asl",
            attributes={
                k: v
                for k, v in inst.items()
                if k
                not in {
                    "video_id",
                    "videoId",
                    "id",
                    "split",
                    "subset",
                    "signer_id",
                    "signer",
                    "url",
                    "video_path",
                }
            },
        )
        gloss_ann = GlossAnnotation(
            gloss_id=f"{video_id}:{gloss}",
            provenance=prov,
            gloss=gloss,
            order=0,
        )
        return VideoAnnotation(
            video_id=video_id,
            provenance=prov,
            video=video_meta,
            split=split,
            signer=signer_meta,
            glosses=[gloss_ann],
            attributes={"native_format": "wlasl_json"},
        )
