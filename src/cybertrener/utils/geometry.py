"""Geometric feature functions computed from 2D landmarks (own algorithmic contribution).

All functions take any object with ``x`` and ``y`` attributes in a common pixel scale.
Functions that can be numerically degenerate return ``None`` instead of a made-up
value, so callers can report "cannot assess" rather than a false verdict.
"""

from __future__ import annotations

import math
from typing import Protocol

#: Segments shorter than this (in pixels) are too short to define a direction.
MIN_SEGMENT_PX = 1e-6


class HasXY(Protocol):
    @property
    def x(self) -> float: ...
    @property
    def y(self) -> float: ...


def distance(a: HasXY, b: HasXY) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def horizontal_separation(a: HasXY, b: HasXY) -> float:
    return abs(a.x - b.x)


def joint_angle(a: HasXY, vertex: HasXY, c: HasXY) -> float | None:
    """Interior angle at ``vertex`` between segments vertex→a and vertex→c, in degrees [0, 180].

    A fully extended joint gives ~180°, a deeply flexed one a small angle.
    """
    v1x, v1y = a.x - vertex.x, a.y - vertex.y
    v2x, v2y = c.x - vertex.x, c.y - vertex.y
    n1, n2 = math.hypot(v1x, v1y), math.hypot(v2x, v2y)
    if n1 < MIN_SEGMENT_PX or n2 < MIN_SEGMENT_PX:
        return None
    cosine = (v1x * v2x + v1y * v2y) / (n1 * n2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def inclination_from_vertical(lower: HasXY, upper: HasXY) -> float | None:
    """Tilt of the segment lower→upper away from the image vertical, in degrees [0, 180].

    0° means ``upper`` is directly above ``lower``; 90° means the segment is horizontal.
    The sign of the tilt (left/right) is discarded on purpose: it depends on which way
    the person faces the side camera.
    """
    dx, dy = upper.x - lower.x, upper.y - lower.y
    if math.hypot(dx, dy) < MIN_SEGMENT_PX:
        return None
    return math.degrees(math.atan2(abs(dx), -dy))


def safe_ratio(numerator: float, denominator: float, *, min_denominator: float) -> float | None:
    """``numerator / denominator``, or ``None`` when the reference scale is unreliable."""
    if denominator < min_denominator:
        return None
    return numerator / denominator
