"""Repetition phase detection from a single flexion angle.

The detector is a small state machine driven by a joint angle that is large at the
top of the movement (extended) and small at the bottom (flexed). Separate thresholds
for leaving and re-entering the top position give hysteresis, so jitter around one
threshold cannot produce phantom repetitions.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class RepPhase(StrEnum):
    TOP = "top"
    DESCENT = "descent"
    BOTTOM = "bottom"
    ASCENT = "ascent"


@dataclass(frozen=True)
class PhaseThresholds:
    #: Angle above which the person is back at the top (rep ends).
    top_deg: float = 160.0
    #: Angle below which a repetition starts. Must be lower than ``top_deg``.
    descent_deg: float = 150.0
    #: Angle below which the required depth counts as reached.
    bottom_deg: float = 100.0
    #: Change of direction is accepted once the angle moved back by this much.
    reversal_deg: float = 8.0

    def __post_init__(self) -> None:
        if not self.bottom_deg < self.descent_deg < self.top_deg:
            raise ValueError("thresholds must satisfy bottom_deg < descent_deg < top_deg")


@dataclass(frozen=True)
class PhaseUpdate:
    phase: RepPhase
    started: bool = False
    completed: bool = False
    #: Only meaningful when ``completed``: whether the required depth was reached.
    reached_bottom: bool = False
    #: Only meaningful when ``completed``: smallest angle seen during the repetition.
    min_angle: float | None = None


class RepPhaseDetector:
    def __init__(self, thresholds: PhaseThresholds | None = None) -> None:
        self._th = thresholds or PhaseThresholds()
        self.reset()

    @property
    def phase(self) -> RepPhase:
        return self._phase

    @property
    def in_rep(self) -> bool:
        return self._phase is not RepPhase.TOP

    def reset(self) -> None:
        self._phase = RepPhase.TOP
        self._min_angle = float("inf")
        self._ascent_peak = float("-inf")
        self._reached_bottom = False

    def update(self, angle: float) -> PhaseUpdate:
        th = self._th
        if self._phase is RepPhase.TOP:
            if angle < th.descent_deg:
                self._min_angle = angle
                self._reached_bottom = False
                self._phase = RepPhase.DESCENT
                self._enter_bottom_if_deep(angle)
                return PhaseUpdate(self._phase, started=True)
            return PhaseUpdate(self._phase)

        self._min_angle = min(self._min_angle, angle)

        if self._phase in (RepPhase.DESCENT, RepPhase.BOTTOM):
            self._enter_bottom_if_deep(angle)
            if angle > self._min_angle + th.reversal_deg:
                self._phase = RepPhase.ASCENT
                self._ascent_peak = angle
        else:  # ASCENT
            self._ascent_peak = max(self._ascent_peak, angle)
            if angle > th.top_deg:
                update = PhaseUpdate(
                    RepPhase.TOP,
                    completed=True,
                    reached_bottom=self._reached_bottom,
                    min_angle=self._min_angle,
                )
                self.reset()
                return update
            if angle < self._ascent_peak - th.reversal_deg:
                # Went down again without finishing the rep ("bounce").
                self._phase = RepPhase.DESCENT
                self._enter_bottom_if_deep(angle)

        return PhaseUpdate(self._phase)

    def _enter_bottom_if_deep(self, angle: float) -> None:
        if angle < self._th.bottom_deg:
            self._reached_bottom = True
            self._phase = RepPhase.BOTTOM
