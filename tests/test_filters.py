import pytest

from cybertrener.utils.filters import ExponentialSmoother, HoldTimer


def test_smoother_starts_at_first_sample_and_converges():
    smoother = ExponentialSmoother(time_constant_s=0.1)
    assert smoother.update(10.0, 0.0) == 10.0
    value = smoother.update(20.0, 0.1)  # one time constant -> ~63% of the step
    assert value == pytest.approx(10.0 + 10.0 * 0.632, abs=0.01)
    assert smoother.update(20.0, 5.0) == pytest.approx(20.0, abs=1e-6)


def test_smoother_is_frame_rate_independent():
    slow, fast = ExponentialSmoother(0.2), ExponentialSmoother(0.2)
    slow.update(0.0, 0.0)
    fast.update(0.0, 0.0)
    slow.update(1.0, 0.4)
    for i in range(1, 41):
        fast.update(1.0, i * 0.01)
    assert fast.value == pytest.approx(slow.value, abs=1e-9)


def test_smoother_reset():
    smoother = ExponentialSmoother(1.0)
    smoother.update(5.0, 0.0)
    smoother.reset()
    assert smoother.value is None
    assert smoother.update(9.0, 10.0) == 9.0


def test_hold_timer_requires_continuous_condition():
    timer = HoldTimer(hold_s=0.2)
    assert not timer.update(True, 0.0)
    assert not timer.update(True, 0.1)
    assert not timer.update(False, 0.15)  # flicker restarts the timer
    assert not timer.update(True, 0.2)
    assert not timer.update(True, 0.3)
    assert timer.update(True, 0.4)
