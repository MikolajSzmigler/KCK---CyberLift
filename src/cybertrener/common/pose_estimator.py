"""Contract of a pose estimator."""

from __future__ import annotations

from typing import Protocol

import numpy as np

from cybertrener.pose.types import PoseFrame


class PoseEstimator(Protocol):
    def estimate(self, image_bgr: np.ndarray, timestamp: float) -> PoseFrame | None:
        """Return landmarks of the dominant person, or ``None`` if nobody was detected."""

    def close(self) -> None: ...
