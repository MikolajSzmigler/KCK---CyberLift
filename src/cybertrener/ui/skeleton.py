"""Skeleton overlay drawn directly on a camera frame (OpenCV, BGR colours)."""

from __future__ import annotations

from collections.abc import Collection

import cv2
import numpy as np

from cybertrener.pose.types import SKELETON_EDGES, Landmark, PoseFrame

_BONE = (255, 163, 92)  # BGR
_BONE_UNCERTAIN = (128, 111, 104)
_JOINT = (244, 237, 234)
_FAULT = (86, 86, 240)
#: Image height at which bones are 2 px thick; thicker on larger images.
_REFERENCE_HEIGHT = 160


def draw_skeleton(
    image: np.ndarray,
    pose: PoseFrame,
    *,
    min_visibility: float,
    highlight: Collection[Landmark] = (),
) -> None:
    """Draw ``pose`` on ``image`` in place, scaling from the pose's own resolution.

    Uncertain landmarks are drawn grey so the user can see *why* a view is unusable.
    Bones and joints in ``highlight`` (the joints of an active fault) are drawn in red.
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
        if not (reliable[a] and reliable[b]):
            color = _BONE_UNCERTAIN
        elif a in highlight and b in highlight:
            color = _FAULT
        else:
            color = _BONE
        cv2.line(image, points[a], points[b], color, bone, cv2.LINE_AA)

    for lm, point in points.items():
        if pose.visibility(lm) <= 0.05:
            continue
        if lm in highlight and reliable[lm]:
            cv2.circle(image, point, joint + 2 * bone, _FAULT, bone, cv2.LINE_AA)
            cv2.circle(image, point, joint + bone, _FAULT, -1, cv2.LINE_AA)
        else:
            cv2.circle(
                image, point, joint, _JOINT if reliable[lm] else _BONE_UNCERTAIN, -1, cv2.LINE_AA
            )
