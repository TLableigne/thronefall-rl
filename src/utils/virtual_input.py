"""Virtual keyboard/mouse input injector for Wayland/Gamescope via evdev UInput."""

from __future__ import annotations

import time
from typing import Any

from evdev import UInput, ecodes


class VirtualInput:
    """Emit virtual keyboard and pointer events via ``/dev/uinput``."""

    def __init__(self, device_name: str = "thronefall-rl-virtual-input") -> None:
        self.device_name = device_name
        capabilities = {
            ecodes.EV_KEY: [
                ecodes.KEY_W,
                ecodes.KEY_A,
                ecodes.KEY_S,
                ecodes.KEY_D,
                ecodes.KEY_E,
                ecodes.KEY_SPACE,
                ecodes.KEY_ESC,
                ecodes.BTN_LEFT,
                ecodes.BTN_RIGHT,
            ],
            ecodes.EV_REL: [ecodes.REL_X, ecodes.REL_Y],
        }
        self._ui = UInput(capabilities, name=self.device_name)

    def __enter__(self) -> VirtualInput:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def press_key(self, key_code: int) -> None:
        """Press and hold a key or button by evdev keycode."""
        self._ui.write(ecodes.EV_KEY, key_code, 1)
        self._ui.syn()

    def release_key(self, key_code: int) -> None:
        """Release a previously pressed key or button."""
        self._ui.write(ecodes.EV_KEY, key_code, 0)
        self._ui.syn()

    def tap_key(self, key_code: int, duration_s: float = 0.05) -> None:
        """Press, wait briefly, and release a key or button."""
        self.press_key(key_code)
        time.sleep(duration_s)
        self.release_key(key_code)

    def move_mouse_rel(self, dx: int, dy: int) -> None:
        """Move the pointer relatively by ``(dx, dy)`` counts."""
        if dx != 0:
            self._ui.write(ecodes.EV_REL, ecodes.REL_X, dx)
        if dy != 0:
            self._ui.write(ecodes.EV_REL, ecodes.REL_Y, dy)
        self._ui.syn()

    def close(self) -> None:
        """Close the virtual uinput device."""
        self._ui.close()
