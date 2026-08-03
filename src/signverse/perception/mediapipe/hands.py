"""MediaPipe Hands-only adapter → canonical hand landmarks (via holistic shell)."""

from __future__ import annotations

from typing import Any

from signverse.perception.config import PerceptionConfig
from signverse.perception.exceptions import PerceptionBackendError
from signverse.perception.mediapipe.converters import convert_hand_landmarks
from signverse.perception.models.frame_result import PerceptionFrame
from signverse.perception.models.holistic import HolisticLandmarks
from signverse.perception.models.landmark import LandmarkMetadata
from signverse.perception.types import HandSide, PerceptionBackendKind


class MediaPipeHandsEngine:
    """Hands solution isolated; returns HolisticLandmarks with hands filled only."""

    kind = PerceptionBackendKind.MEDIAPIPE_HANDS

    def __init__(self, config: PerceptionConfig) -> None:
        self.config = config
        self._hands: Any = None

    def open(self) -> None:
        if self._hands is not None:
            return
        try:
            import mediapipe as mp  # type: ignore[import-not-found]
        except ImportError as exc:
            raise PerceptionBackendError(
                "MediaPipe is not installed. Install optional extra: "
                "pip install 'signverse[perception]'"
            ) from exc
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=self.config.static_image_mode,
            max_num_hands=self.config.max_num_hands,
            model_complexity=min(self.config.model_complexity, 1),
            min_detection_confidence=self.config.min_detection_confidence,
            min_tracking_confidence=self.config.min_tracking_confidence,
        )

    def close(self) -> None:
        if self._hands is not None:
            try:
                self._hands.close()
            except Exception:  # noqa: BLE001
                pass
            self._hands = None

    def process_rgb(self, image: Any, *, frame: PerceptionFrame) -> HolisticLandmarks:
        self.open()
        assert self._hands is not None
        results = self._hands.process(image)
        left = convert_hand_landmarks(None, side=HandSide.LEFT)
        right = convert_hand_landmarks(None, side=HandSide.RIGHT)
        multi = getattr(results, "multi_hand_landmarks", None) or []
        handedness = getattr(results, "multi_handedness", None) or []
        for i, hand_lms in enumerate(multi):
            label = "Unknown"
            score = None
            if i < len(handedness):
                cats = getattr(handedness[i], "classification", None) or []
                if cats:
                    label = getattr(cats[0], "label", "Unknown")
                    score = getattr(cats[0], "score", None)
            converted = convert_hand_landmarks(
                hand_lms,
                side=HandSide.LEFT if str(label).lower().startswith("left") else HandSide.RIGHT,
                confidence=float(score) if score is not None else None,
            )
            if converted.side is HandSide.LEFT:
                left = converted
            else:
                right = converted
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
        return HolisticLandmarks(
            left_hand=left,
            right_hand=right,
            metadata=metadata,
        )
