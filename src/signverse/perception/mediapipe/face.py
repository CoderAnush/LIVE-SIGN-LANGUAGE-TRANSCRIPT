"""MediaPipe Face Mesh adapter (landmarks only, no mesh features)."""

from __future__ import annotations

from typing import Any

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionBackendError
from signverse.perception.mediapipe.converters import convert_face_landmarks
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.types import PerceptionBackendKind


class MediaPipeFaceEngine:
    kind = PerceptionBackendKind.MEDIAPIPE_FACE

    def __init__(self, config: PerceptionConfig) -> None:
        self.config = config
        self._face: Any = None

    def open(self) -> None:
        if self._face is not None:
            return
        try:
            import mediapipe as mp  # type: ignore[import-not-found]
        except ImportError as exc:
            raise PerceptionBackendError(
                "MediaPipe is not installed. Install optional extra: "
                "pip install 'signverse[perception]'"
            ) from exc
        self._face = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=self.config.static_image_mode,
            max_num_faces=1,
            refine_landmarks=self.config.refine_face_landmarks,
            min_detection_confidence=self.config.min_detection_confidence,
            min_tracking_confidence=self.config.min_tracking_confidence,
        )

    def close(self) -> None:
        if self._face is not None:
            try:
                self._face.close()
            except Exception:  # noqa: BLE001
                pass
            self._face = None

    def process_rgb(self, image: Any, *, frame: PerceptionFrame) -> HolisticLandmarks:
        self.open()
        assert self._face is not None
        results = self._face.process(image)
        multi = getattr(results, "multi_face_landmarks", None) or []
        raw = multi[0] if multi else None
        face = convert_face_landmarks(raw)
        metadata = LandmarkMetadata(
            backend=self.kind.value,
            model_complexity=self.config.model_complexity,
            frame_index=frame.frame_index,
            video_id=frame.video_id,
            timestamp_sec=frame.timestamp_sec,
            width=frame.width,
            height=frame.height,
        )
        del results
        return HolisticLandmarks(face=face, metadata=metadata)
