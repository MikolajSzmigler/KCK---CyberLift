"""Contract of a camera frame source and the data it delivers."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

import numpy as np


class StreamStatus(StrEnum):
    OK = "ok"
    #: The source is open but has not delivered a fresh frame recently.
    STALE = "stale"
    #: The source could not be opened or the connection was lost.
    DOWN = "down"


@dataclass(frozen=True, eq=False)
class Frame:
    image: np.ndarray
    #: ``time.monotonic()`` at the moment the frame was read from the source.
    timestamp: float
    seq: int


class FrameSource(Protocol):
    def start(self) -> None: ...

    def read(self) -> Frame | None:
        """Newest frame so far (the same object until a newer one arrives)."""

    def status(self, now: float, stale_after_s: float) -> StreamStatus: ...

    def stop(self) -> None: ...
