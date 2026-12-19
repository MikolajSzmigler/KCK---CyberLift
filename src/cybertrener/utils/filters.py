"""Signal conditioning for per-frame features: smoothing and stable boolean decisions."""

from __future__ import annotations

import math


class ExponentialSmoother:
    """Time-aware exponential moving average.

    The smoothing factor is derived from the real time step, so behaviour does not
    depend on the frame rate: ``alpha = 1 - exp(-dt / time_constant)``.
    """

    def __init__(self, time_constant_s: float) -> None:
        if time_constant_s < 0:
            raise ValueError("time_constant_s must be non-negative")
        self._tau = time_constant_s
        self._value: float | None = None
        self._last_t: float | None = None

    @property
    def value(self) -> float | None:
        return self._value

    def update(self, sample: float, t: float) -> float:
        if self._value is None or self._last_t is None or self._tau == 0:
            self._value = sample
        else:
            dt = max(0.0, t - self._last_t)
            alpha = 1.0 - math.exp(-dt / self._tau)
            self._value += alpha * (sample - self._value)
        self._last_t = t
        return self._value

    def reset(self) -> None:
        self._value = None
        self._last_t = None


class HoldTimer:
    """Turns a flickering per-frame condition into a stable decision.

    ``update`` returns ``True`` only once the condition has been continuously true
    for ``hold_s`` seconds; a single false sample restarts the timer.
    """

    def __init__(self, hold_s: float) -> None:
        self._hold_s = hold_s
        self._since: float | None = None

    def update(self, condition: bool, t: float) -> bool:
        if not condition:
            self._since = None
            return False
        if self._since is None:
            self._since = t
        return t - self._since >= self._hold_s

    def reset(self) -> None:
        self._since = None
