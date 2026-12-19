"""Pose data model shared by estimators, analysis and UI.

Landmark indices follow MediaPipe Pose. LEFT/RIGHT always refer to the person's
own body side, never to the side of the screen.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum, StrEnum

import numpy as np


class View(StrEnum):
    """Camera viewpoint. Each view contributes different features to the analysis."""

    FRONT = "front"
    SIDE = "side"


class Landmark(IntEnum):
    NOSE = 0
    LEFT_EYE_INNER = 1
    LEFT_EYE = 2
    LEFT_EYE_OUTER = 3
    RIGHT_EYE_INNER = 4
    RIGHT_EYE = 5
    RIGHT_EYE_OUTER = 6
    LEFT_EAR = 7
    RIGHT_EAR = 8
    MOUTH_LEFT = 9
    MOUTH_RIGHT = 10
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_PINKY = 17
    RIGHT_PINKY = 18
    LEFT_INDEX = 19
    RIGHT_INDEX = 20
    LEFT_THUMB = 21
    RIGHT_THUMB = 22
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28
    LEFT_HEEL = 29
    RIGHT_HEEL = 30
    LEFT_FOOT_INDEX = 31
    RIGHT_FOOT_INDEX = 32


LANDMARK_COUNT = len(Landmark)

#: Bones drawn by the overlay (face and hand details are intentionally skipped).
SKELETON_EDGES: tuple[tuple[Landmark, Landmark], ...] = (
    (Landmark.LEFT_SHOULDER, Landmark.RIGHT_SHOULDER),
    (Landmark.LEFT_SHOULDER, Landmark.LEFT_ELBOW),
    (Landmark.LEFT_ELBOW, Landmark.LEFT_WRIST),
    (Landmark.RIGHT_SHOULDER, Landmark.RIGHT_ELBOW),
    (Landmark.RIGHT_ELBOW, Landmark.RIGHT_WRIST),
    (Landmark.LEFT_SHOULDER, Landmark.LEFT_HIP),
    (Landmark.RIGHT_SHOULDER, Landmark.RIGHT_HIP),
    (Landmark.LEFT_HIP, Landmark.RIGHT_HIP),
    (Landmark.LEFT_HIP, Landmark.LEFT_KNEE),
    (Landmark.LEFT_KNEE, Landmark.LEFT_ANKLE),
    (Landmark.RIGHT_HIP, Landmark.RIGHT_KNEE),
    (Landmark.RIGHT_KNEE, Landmark.RIGHT_ANKLE),
)


@dataclass(frozen=True, slots=True)
class Point:
    """A landmark in pixel coordinates (y grows downwards) with its visibility score."""

    x: float
    y: float
    visibility: float = 1.0


@dataclass(frozen=True, eq=False)
class PoseFrame:
    """Landmarks of one person in one view at one instant.

    ``landmarks`` has shape ``(33, 3)``: x [px], y [px], visibility [0..1].
    Pixel units give both axes a common scale, which angle computations require.
    """

    timestamp: float
    width: int
    height: int
    landmarks: np.ndarray

    def __post_init__(self) -> None:
        if self.landmarks.shape != (LANDMARK_COUNT, 3):
            raise ValueError(f"expected landmarks of shape (33, 3), got {self.landmarks.shape}")

    def point(self, landmark: Landmark) -> Point:
        x, y, visibility = self.landmarks[landmark]
        return Point(float(x), float(y), float(visibility))

    def visibility(self, landmark: Landmark) -> float:
        return float(self.landmarks[landmark, 2])

    def min_visibility(self, landmarks: Iterable[Landmark]) -> float:
        return min(self.visibility(lm) for lm in landmarks)

    def missing(self, landmarks: Iterable[Landmark], threshold: float) -> tuple[Landmark, ...]:
        """Landmarks that are below ``threshold`` visibility or outside the image."""
        return tuple(lm for lm in landmarks if not self._usable(lm, threshold))

    def _usable(self, landmark: Landmark, threshold: float) -> bool:
        x, y, visibility = self.landmarks[landmark]
        return visibility >= threshold and 0.0 <= x <= self.width and 0.0 <= y <= self.height
