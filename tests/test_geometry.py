import pytest

from cybertrener.pose.types import Point
from cybertrener.utils.geometry import (
    distance,
    horizontal_separation,
    inclination_from_vertical,
    joint_angle,
    safe_ratio,
)


def test_joint_angle_straight_and_right():
    assert joint_angle(Point(0, 0), Point(0, 10), Point(0, 20)) == pytest.approx(180.0)
    assert joint_angle(Point(10, 0), Point(0, 0), Point(0, 10)) == pytest.approx(90.0)


def test_joint_angle_is_scale_and_rotation_invariant():
    base = joint_angle(Point(3, 1), Point(0, 0), Point(1, 4))
    scaled = joint_angle(Point(30, 10), Point(0, 0), Point(10, 40))
    rotated = joint_angle(Point(-1, 3), Point(0, 0), Point(-4, 1))  # rotated by 90 degrees
    assert scaled == pytest.approx(base)
    assert rotated == pytest.approx(base)


def test_joint_angle_degenerate_segment_is_not_assessable():
    assert joint_angle(Point(5, 5), Point(5, 5), Point(0, 10)) is None


def test_inclination_from_vertical():
    hip = Point(100, 200)
    assert inclination_from_vertical(hip, Point(100, 100)) == pytest.approx(0.0)
    assert inclination_from_vertical(hip, Point(200, 100)) == pytest.approx(45.0)
    # Direction of the lean (left/right in the image) must not matter.
    assert inclination_from_vertical(hip, Point(0, 100)) == pytest.approx(45.0)
    assert inclination_from_vertical(hip, Point(200, 200)) == pytest.approx(90.0)
    assert inclination_from_vertical(hip, hip) is None


def test_distances():
    assert distance(Point(0, 0), Point(3, 4)) == pytest.approx(5.0)
    assert horizontal_separation(Point(10, 0), Point(4, 99)) == pytest.approx(6.0)


def test_safe_ratio_rejects_unreliable_scale():
    assert safe_ratio(5.0, 10.0, min_denominator=1.0) == pytest.approx(0.5)
    assert safe_ratio(5.0, 0.5, min_denominator=1.0) is None
