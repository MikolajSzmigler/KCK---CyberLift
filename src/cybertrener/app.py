"""Stage 1 preview: both camera views with the skeleton and a deadlift repetition counter.

Usage: cybertrener [--front SOURCE] [--side SOURCE]   (q quits)
Technique assessment, voice control and the session summary are planned for later stages.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
import time

import cv2
import numpy as np

from cybertrener.analysis.phases import PhaseThresholds, RepPhaseDetector
from cybertrener.capture.rig import StereoRig, ViewSnapshot, ViewTracker
from cybertrener.capture.stream import CameraStream
from cybertrener.config import AppConfig, load_config, resolve_config_path
from cybertrener.pose.estimator import MediaPipePoseEstimator
from cybertrener.pose.types import Landmark, PoseFrame, View
from cybertrener.ui.skeleton import draw_skeleton
from cybertrener.utils.filters import ExponentialSmoother
from cybertrener.utils.geometry import joint_angle

_MIN_VISIBILITY = 0.6
_PANEL_HEIGHT = 540
#: Hip angle (shoulder-hip-knee) limits of the deadlift phases; provisional values.
_PHASES = PhaseThresholds(top_deg=155.0, descent_deg=145.0, bottom_deg=110.0)
_SIDES = (
    (Landmark.LEFT_SHOULDER, Landmark.LEFT_HIP, Landmark.LEFT_KNEE),
    (Landmark.RIGHT_SHOULDER, Landmark.RIGHT_HIP, Landmark.RIGHT_KNEE),
)


def hip_angle(pose: PoseFrame | None) -> float | None:
    """Hip angle of the better visible body side, ``None`` when it cannot be measured."""
    if pose is None:
        return None
    chain = max(_SIDES, key=pose.min_visibility)
    if pose.missing(chain, _MIN_VISIBILITY):
        return None
    return joint_angle(*(pose.point(landmark) for landmark in chain))


def _panel(snapshot: ViewSnapshot) -> np.ndarray:
    if snapshot.frame is None:
        return np.zeros((_PANEL_HEIGHT, _PANEL_HEIGHT * 4 // 3, 3), dtype=np.uint8)
    source = snapshot.frame.image
    width = round(source.shape[1] * _PANEL_HEIGHT / source.shape[0])
    image = cv2.resize(source, (width, _PANEL_HEIGHT))
    if snapshot.pose is not None:
        draw_skeleton(image, snapshot.pose, min_visibility=_MIN_VISIBILITY)
    return image


def _build_rig(config: AppConfig) -> StereoRig:
    cameras = {View.FRONT: config.cameras.front, View.SIDE: config.cameras.side}
    return StereoRig(
        {
            view: ViewTracker(
                view,
                CameraStream(camera, name=view.value, reconnect_s=config.cameras.reconnect_s),
                MediaPipePoseEstimator(config.pose),
                stale_after_s=config.cameras.stale_after_s,
            )
            for view, camera in cameras.items()
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Cybertrener - etap 1: podgląd i licznik")
    parser.add_argument("--front", help="kamera przednia: indeks, URL lub plik wideo")
    parser.add_argument("--side", help="kamera boczna: indeks, URL lub plik wideo")
    args = parser.parse_args()

    config = load_config(resolve_config_path(None))
    cameras = config.cameras
    if args.front is not None:
        cameras = replace(cameras, front=replace(cameras.front, source=args.front))
    if args.side is not None:
        cameras = replace(cameras, side=replace(cameras.side, source=args.side))
    rig = _build_rig(replace(config, cameras=cameras))

    detector = RepPhaseDetector(_PHASES)
    smoother = ExponentialSmoother(0.1)
    reps = 0
    rig.start()
    try:
        while cv2.waitKey(15) & 0xFF != ord("q"):
            snapshots = rig.poll(time.monotonic())
            angle = hip_angle(snapshots[View.SIDE].pose)
            if angle is not None:
                update = detector.update(smoother.update(angle, time.monotonic()))
                reps += update.completed
            canvas = np.hstack([_panel(snapshots[view]) for view in View])
            label = f"REPS: {reps}   PHASE: {detector.phase.value.upper()}"
            cv2.putText(canvas, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)
            cv2.imshow("Cybertrener - etap 1", canvas)
    finally:
        rig.close()
        cv2.destroyAllWindows()
