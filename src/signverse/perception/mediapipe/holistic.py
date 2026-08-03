"""MediaPipe Holistic adapter — never exposes raw MediaPipe result types."""

from __future__ import annotations

from typing import Any

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionBackendError
from signverse.perception.mediapipe.converters import (
    convert_face_landmarks,
    convert_hand_landmarks,
    convert_pose_landmarks,
)
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.types import ColorSpace, HandSide, PerceptionBackendKind


class MediaPipeHolisticEngine:
    """Isolate MediaPipe Holistic and emit canonical :class:`HolisticLandmarks` only."""

    kind = PerceptionBackendKind.MEDIAPIPE_HOLISTIC

    def __init__(self, config: PerceptionConfig) -> None:
        self.config = config
        self._holistic: Any = None

    def open(self) -> None:
        if self._holistic is not None:
            return
        try:
            import mediapipe as mp  # type: ignore[import-not-found]
        except ImportError as exc:
            raise PerceptionBackendError(
                "MediaPipe is not installed. Install optional extra: "
                "pip install 'signverse[perception]'"
            ) from exc
        try:
            self._holistic = mp.solutions.holistic.Holistic(
                static_image_mode=self.config.static_image_mode,
                model_complexity=self.config.model_complexity,
                refine_face_landmarks=self.config.refine_face_landmarks,
                min_detection_confidence=self.config.min_detection_confidence,
                min_tracking_confidence=self.config.min_tracking_confidence,
                enable_segmentation=self.config.enable_segmentation,
            )
        except Exception as exc:  # noqa: BLE001
            raise PerceptionBackendError(f"Failed to initialize MediaPipe Holistic: {exc}") from exc

    def close(self) -> None:
        if self._holistic is not None:
            try:
                self._holistic.close()
            except Exception:  # noqa: BLE001
                pass
            self._holistic = None

    def __enter__(self) -> MediaPipeHolisticEngine:
        self.open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def process_rgb(
        self,
        image: Any,
        *,
        frame: PerceptionFrame,
    ) -> HolisticLandmarks:
        """Process an RGB HxWx3 array-like image; returns only canonical models."""
        self.open()
        assert self._holistic is not None
        try:
            # MediaPipe expects RGB contiguous array.
            results = self._holistic.process(image)
        except Exception as exc:  # noqa: BLE001
            raise PerceptionBackendError(f"MediaPipe Holistic process failed: {exc}") from exc
        return self._to_canonical(results, frame=frame)

    def _to_canonical(self, results: Any, *, frame: PerceptionFrame) -> HolisticLandmarks:
        pose = convert_pose_landmarks(getattr(results, "pose_landmarks", None))
        face = convert_face_landmarks(getattr(results, "face_landmarks", None))
        left = convert_hand_landmarks(
            getattr(results, "left_hand_landmarks", None),
            side=HandSide.LEFT,
        )
        right = convert_hand_landmarks(
            getattr(results, "right_hand_landmarks", None),
            side=HandSide.RIGHT,
        )
        metadata = LandmarkMetadata(
            backend=self.kind.value,
            model_complexity=self.config.model_complexity,
            frame_index=frame.frame_index,
            video_id=frame.video_id,
            timestamp_sec=frame.timestamp_sec,
            width=frame.width,
            height=frame.height,
            attributes={"color_space": ColorSpace.RGB.value},
        )
        # Do not retain raw MediaPipe objects.
        del results
        return HolisticLandmarks(
            pose=pose,
            face=face,
            left_hand=left,
            right_hand=right,
            metadata=metadata,
        )
