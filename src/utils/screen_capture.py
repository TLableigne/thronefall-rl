"""Fast screen capture utility for Gamescope/XWayland using mss and OpenCV."""

from __future__ import annotations

from typing import Any

import cv2
import mss
import numpy as np


class ScreenCapture:
    """Capture and preprocess frames from a target screen region."""

    def __init__(
        self,
        monitor: dict[str, int] | None = None,
        resize_shape: tuple[int, int] | None = None,
    ) -> None:
        self._sct = mss.mss()
        self.monitor: dict[str, int] = monitor or self._sct.monitors[1]
        self.resize_shape: tuple[int, int] | None = resize_shape

    def __enter__(self) -> ScreenCapture:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def grab(self) -> np.ndarray:
        """Grab a frame from the configured monitor and return an RGB uint8 array."""
        raw = np.asarray(self._sct.grab(self.monitor), dtype=np.uint8)
        frame = cv2.cvtColor(raw, cv2.COLOR_BGRA2RGB)
        if self.resize_shape is not None:
            width, height = self.resize_shape
            frame = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
        return frame

    def close(self) -> None:
        """Close the underlying mss capture instance."""
        self._sct.close()
