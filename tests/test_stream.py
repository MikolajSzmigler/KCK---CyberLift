"""Frame transforms of a camera stream: rotation and mirroring."""

from __future__ import annotations

import numpy as np
import pytest

from cybertrener.capture.stream import CameraStream
from cybertrener.config import CameraConfig

HEIGHT, WIDTH = 4, 6


def make_image() -> np.ndarray:
    """Landscape image whose top-left pixel is marked, so the direction of a turn is visible."""
    image = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
    image[0, 0] = (255, 255, 255)
    return image


def transform(config: CameraConfig) -> np.ndarray:
    return CameraStream(config, name="test", reconnect_s=1.0)._transform(make_image())


def test_no_rotation_keeps_the_image():
    assert transform(CameraConfig(rotate=0)).shape[:2] == (HEIGHT, WIDTH)


@pytest.mark.parametrize("degrees", [90, 270])
def test_quarter_turns_swap_width_and_height(degrees):
    assert transform(CameraConfig(rotate=degrees)).shape[:2] == (WIDTH, HEIGHT)


def test_half_turn_keeps_the_size():
    assert transform(CameraConfig(rotate=180)).shape[:2] == (HEIGHT, WIDTH)


def test_clockwise_quarter_turn_moves_top_left_to_top_right():
    rotated = transform(CameraConfig(rotate=90))
    assert rotated[0, HEIGHT - 1].tolist() == [255, 255, 255]


def test_counterclockwise_quarter_turn_moves_top_left_to_bottom_left():
    rotated = transform(CameraConfig(rotate=270))
    assert rotated[WIDTH - 1, 0].tolist() == [255, 255, 255]


def test_rotation_is_taken_modulo_a_full_turn():
    assert transform(CameraConfig(rotate=450)).shape[:2] == (WIDTH, HEIGHT)


def test_mirror_flips_horizontally():
    mirrored = transform(CameraConfig(mirror=True))
    assert mirrored[0, WIDTH - 1].tolist() == [255, 255, 255]
