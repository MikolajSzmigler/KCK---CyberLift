"""Skeleton overlay drawn directly on a camera frame (OpenCV, BGR colours)."""

from __future__ import annotations

import cv2
import numpy as np

from cybertrener.pose.types import SKELETON_EDGES, PoseFrame

_BONE = (255, 163, 92)  # BGR
_BONE_UNCERTAIN = (128, 111, 104)
_JOINT = (244, 237, 234)
#: Image height at which bones are 2 px thick; thicker on larger images.
_REFERENCE_HEIGHT = 160


def draw_skeleton(
    image: np.ndarray,
    pose: PoseFrame,
    *,
    min_visibility: float,
) -> None:
    """Draw ``pose`` on ``image`` in place, scaling from the pose's own resolution.

    Uncertain landmarks are drawn grey so the user can see why a view is unusable.
    """
    sx = image.shape[1] / pose.width
    sy = image.shape[0] / pose.height
    points = {
        lm: (round(pose.landmarks[lm, 0] * sx), round(pose.landmarks[lm, 1] * sy))
        for edge in SKELETON_EDGES
        for lm in edge
    }
    reliable = {lm: pose.visibility(lm) >= min_visibility for lm in points}
    bone = max(2, round(image.shape[0] / _REFERENCE_HEIGHT))
    joint = bone + 2

    for a, b in SKELETON_EDGES:
        if pose.visibility(a) <= 0.05 or pose.visibility(b) <= 0.05:
            continue
        color = _BONE if reliable[a] and reliable[b] else _BONE_UNCERTAIN
        cv2.line(image, points[a], points[b], color, bone, cv2.LINE_AA)

    for lm, point in points.items():
        if pose.visibility(lm) <= 0.05:
            continue
        color = _JOINT if reliable[lm] else _BONE_UNCERTAIN
        cv2.circle(image, point, joint, color, -1, cv2.LINE_AA)
