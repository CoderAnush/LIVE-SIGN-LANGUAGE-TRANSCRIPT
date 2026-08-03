"""MediaPipe Pose-only adapter."""

from __future__ import annotations

from typing import Any

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionBackendError
from signverse.perception.mediapipe.converters import convert_pose_landmarks
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.types import PerceptionBackendKind


class MediaPipePoseEngine:
    kind = PerceptionBackendKind.MEDIAPIPE_POSE

    def __init__(self, config: PerceptionConfig) -> None:
        self.config = config
        self._pose: Any = None

    def open(self) -> None:
        if self._pose is not None:
            return
        try:
            import mediapipe as mp  # type: ignore[import-not-found]
        except ImportError as exc:
            raise PerceptionBackendError(
                "MediaPipe is not installed. Install optional extra: "
                "pip install 'signverse[perception]'"
            ) from exc
        self._pose = mp.solutions.pose.Pose(
            static_image_mode=self.config.static_image_mode,
            model_complexity=self.config.model_complexity,
            min_detection_confidence=self.config.min_detection_confidence,
            min_tracking_confidence=self.config.min_tracking_confidence,
            enable_segmentation=self.config.enable_segmentation,
        )

    def close(self) -> None:
        if self._pose is not None:
            try:
                self._pose.close()
            except Exception:  # noqa: BLE001
                pass
            self._pose = None

    def process_rgb(self, image: Any, *, frame: PerceptionFrame) -> HolisticLandmarks:
        self.open()
        assert self._pose is not None
        results = self._pose.process(image)
        pose = convert_pose_landmarks(getattr(results, "pose_landmarks", None))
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
        return HolisticLandmarks(pose=pose, metadata=metadata)
