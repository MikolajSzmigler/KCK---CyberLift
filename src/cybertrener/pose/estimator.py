"""Pose estimators: turn a BGR image into a :class:`PoseFrame`.

MediaPipe only supplies the observations (landmarks). All assessment logic lives
in :mod:`cybertrener.utils`, :mod:`cybertrener.analysis` and :mod:`cybertrener.exercises`.
"""

from __future__ import annotations

import numpy as np

from cybertrener.config import PoseConfig
from cybertrener.pose.types import PoseFrame


class MediaPipePoseEstimator:
    """Wrapper around the legacy ``mp.solutions.pose`` API (mediapipe 0.10.14).

    The solution keeps tracking state between frames, so use one instance per camera.
    """

    def __init__(self, config: PoseConfig | None = None) -> None:
        import mediapipe as mp  # heavy import, deferred so tests and --demo do not need it

        config = config or PoseConfig()
        self._pose = mp.solutions.pose.Pose(
            model_complexity=config.model_complexity,
            min_detection_confidence=config.min_detection_confidence,
            min_tracking_confidence=config.min_tracking_confidence,
        )

    def estimate(self, image_bgr: np.ndarray, timestamp: float) -> PoseFrame | None:
        height, width = image_bgr.shape[:2]
        rgb = np.ascontiguousarray(image_bgr[:, :, ::-1])
        rgb.flags.writeable = False  # lets MediaPipe pass the buffer by reference
        result = self._pose.process(rgb)
        if result.pose_landmarks is None:
            return None
        landmarks = np.array(
            [(lm.x * width, lm.y * height, lm.visibility) for lm in result.pose_landmarks.landmark],
            dtype=np.float32,
        )
        return PoseFrame(timestamp=timestamp, width=width, height=height, landmarks=landmarks)

    def close(self) -> None:
        self._pose.close()
