"""Frame sources: a background reader that always exposes the newest frame.

Reading in a thread keeps the UI responsive and prevents OpenCV's internal buffer
from serving stale frames, which would desynchronize the two views.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
import threading
import time

import cv2
import numpy as np

from cybertrener.common.frame_source import Frame, StreamStatus
from cybertrener.config import CameraConfig

log = logging.getLogger(__name__)

_ROTATIONS = {
    90: cv2.ROTATE_90_CLOCKWISE,
    180: cv2.ROTATE_180,
    270: cv2.ROTATE_90_COUNTERCLOCKWISE,
}


def parse_source(value: int | str) -> int | str:
    """Accept ``"0"`` as a device index; leave URLs and file paths untouched."""
    if isinstance(value, str) and value.strip().isdigit():
        return int(value)
    return value


class CameraStream:
    """Threaded reader for a camera index, a network stream URL or a video file."""

    def __init__(self, config: CameraConfig, *, name: str, reconnect_s: float = 2.0) -> None:
        self._source = parse_source(config.source)
        self._config = config
        self._name = name
        self._reconnect_s = reconnect_s
        self._is_file = isinstance(self._source, str) and Path(self._source).is_file()
        self._lock = threading.Lock()
        self._frame: Frame | None = None
        self._connected = False
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        # The first open happens on the caller's (main) thread: macOS can only show the
        # camera permission prompt from there. Later reconnects skip that request.
        capture = self._open()
        os.environ.setdefault("OPENCV_AVFOUNDATION_SKIP_AUTH", "1")
        self._thread = threading.Thread(
            target=self._run, args=(capture,), name=f"camera-{self._name}", daemon=True
        )
        self._thread.start()

    def read(self) -> Frame | None:
        with self._lock:
            return self._frame

    def status(self, now: float, stale_after_s: float) -> StreamStatus:
        with self._lock:
            frame, connected = self._frame, self._connected
        if not connected:
            return StreamStatus.DOWN
        if frame is None or now - frame.timestamp > stale_after_s:
            return StreamStatus.STALE
        return StreamStatus.OK

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)

    # ------------------------------------------------------------------ internals

    def _open(self) -> cv2.VideoCapture | None:
        capture = cv2.VideoCapture(self._source)
        if not capture.isOpened():
            capture.release()
            log.warning("Kamera '%s': nie można otworzyć źródła %r", self._name, self._source)
            return None
        if not self._is_file:
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        log.info("Kamera '%s': otwarto źródło %r", self._name, self._source)
        return capture

    def _run(self, capture: cv2.VideoCapture | None) -> None:
        seq = 0
        while not self._stop.is_set():
            if capture is None:
                if self._stop.wait(self._reconnect_s):
                    break
                capture = self._open()
                continue

            with self._lock:
                self._connected = True
            frame_period = self._file_frame_period(capture)
            while not self._stop.is_set():
                ok, image = capture.read()
                if not ok or image is None:
                    break
                seq += 1
                frame = Frame(self._transform(image), time.monotonic(), seq)
                with self._lock:
                    self._frame = frame
                if frame_period:
                    self._stop.wait(frame_period)  # play files back in real time

            capture.release()
            capture = None
            with self._lock:
                self._connected = False
            if self._is_file:
                log.info("Kamera '%s': koniec pliku wideo", self._name)
                break
            log.warning("Kamera '%s': utracono obraz, ponawiam połączenie", self._name)

    def _file_frame_period(self, capture: cv2.VideoCapture) -> float:
        if not self._is_file:
            return 0.0
        fps = capture.get(cv2.CAP_PROP_FPS)
        return 1.0 / fps if fps and fps > 1.0 else 1.0 / 30.0

    def _transform(self, image: np.ndarray) -> np.ndarray:
        # ``cv2.ROTATE_90_CLOCKWISE`` is 0, so compare with None instead of testing truthiness.
        rotation = _ROTATIONS.get(self._config.rotate % 360)
        if rotation is not None:
            image = cv2.rotate(image, rotation)
        if self._config.mirror:
            image = cv2.flip(image, 1)
        return image
