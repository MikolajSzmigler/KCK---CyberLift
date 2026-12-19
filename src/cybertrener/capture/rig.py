"""The two-camera rig: per-view capture + pose estimation, polled once per UI tick."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from cybertrener.common.frame_source import Frame, FrameSource, StreamStatus
from cybertrener.common.pose_estimator import PoseEstimator
from cybertrener.pose.types import PoseFrame, View


@dataclass(frozen=True)
class ViewSnapshot:
    """What one camera currently knows. ``pose`` is ``None`` when unusable or absent."""

    view: View
    status: StreamStatus
    frame: Frame | None
    pose: PoseFrame | None


class ViewTracker:
    def __init__(
        self, view: View, source: FrameSource, estimator: PoseEstimator, *, stale_after_s: float
    ) -> None:
        self.view = view
        self._source = source
        self._estimator = estimator
        self._stale_after_s = stale_after_s
        self._last_seq = -1
        self._pose: PoseFrame | None = None

    def start(self) -> None:
        self._source.start()

    def poll(self, now: float) -> ViewSnapshot:
        frame = self._source.read()
        if frame is not None and frame.seq != self._last_seq:
            self._last_seq = frame.seq
            self._pose = self._estimator.estimate(frame.image, frame.timestamp)
        status = self._source.status(now, self._stale_after_s)
        # A pose computed from an old frame says nothing about the present.
        pose = self._pose if status is StreamStatus.OK else None
        return ViewSnapshot(self.view, status, frame, pose)

    def close(self) -> None:
        self._source.stop()
        self._estimator.close()


class StereoRig:
    def __init__(self, trackers: Mapping[View, ViewTracker]) -> None:
        missing = set(View) - set(trackers)
        if missing:
            raise ValueError(f"rig requires all views, missing: {sorted(missing)}")
        self._trackers = dict(trackers)

    def start(self) -> None:
        for tracker in self._trackers.values():
            tracker.start()

    def poll(self, now: float) -> dict[View, ViewSnapshot]:
        return {view: tracker.poll(now) for view, tracker in self._trackers.items()}

    def close(self) -> None:
        for tracker in self._trackers.values():
            tracker.close()


def capture_skew(snapshots: Mapping[View, ViewSnapshot]) -> float | None:
    """Capture-time difference between the newest frames of both views, in seconds."""
    front, side = snapshots[View.FRONT].frame, snapshots[View.SIDE].frame
    if front is None or side is None:
        return None
    return abs(front.timestamp - side.timestamp)
